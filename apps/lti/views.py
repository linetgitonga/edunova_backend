from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import LTIPlatform, LTILaunch, LTIGradePassback
from .authentication import LTIAuthentication
from .utils import validate_lti_jwt, create_deep_linking_response
import json
import secrets

@method_decorator(csrf_exempt, name='dispatch')
class LTILoginView(View):
    """LTI 1.3 login initiation endpoint."""
    
    def post(self, request):
        # Get login parameters
        issuer = request.POST.get('iss')
        login_hint = request.POST.get('login_hint')
        target_link_uri = request.POST.get('target_link_uri')
        lti_message_hint = request.POST.get('lti_message_hint', '')
        
        try:
            # Get platform configuration
            platform = LTIPlatform.objects.get(issuer=issuer)
            
            # Generate state and nonce
            state = secrets.token_urlsafe(32)
            nonce = secrets.token_urlsafe(32)
            
            # Store state in session for validation
            request.session[f'lti_state_{state}'] = {
                'nonce': nonce,
                'target_link_uri': target_link_uri,
            }
            
            # Build authorization URL
            auth_params = {
                'response_type': 'id_token',
                'response_mode': 'form_post',
                'client_id': platform.client_id,
                'redirect_uri': target_link_uri,
                'scope': 'openid',
                'state': state,
                'nonce': nonce,
                'login_hint': login_hint,
                'lti_message_hint': lti_message_hint,
            }
            
            # Redirect to platform for authentication
            auth_url = f"{platform.auth_login_url}?" + "&".join([
                f"{k}={v}" for k, v in auth_params.items()
            ])
            
            return redirect(auth_url)
            
        except LTIPlatform.DoesNotExist:
            return HttpResponse('Invalid issuer', status=400)
        except Exception as e:
            return HttpResponse(f'Login error: {str(e)}', status=500)

@method_decorator(csrf_exempt, name='dispatch')
class LTILaunchView(View):
    """LTI 1.3 launch endpoint."""
    
    def post(self, request):
        try:
            # Get parameters
            id_token = request.POST.get('id_token')
            state = request.POST.get('state')
            
            if not id_token:
                return HttpResponse('Missing id_token', status=400)
            
            # Validate state
            session_key = f'lti_state_{state}'
            if session_key not in request.session:
                return HttpResponse('Invalid state', status=400)
            
            session_data = request.session[session_key]
            
            # Validate JWT token
            claims = validate_lti_jwt(id_token)
            
            # Verify nonce
            if claims.get('nonce') != session_data.get('nonce'):
                return HttpResponse('Invalid nonce', status=400)
            
            # Process launch
            auth = LTIAuthentication()
            user, _ = auth.authenticate(request)
            
            if not user:
                return HttpResponse('Authentication failed', status=401)
            
            # Clean up session
            del request.session[session_key]
            
            # Check message type
            message_type = claims.get(
                'https://purl.imsglobal.org/spec/lti/claim/message_type'
            )
            
            if message_type == 'LtiResourceLinkRequest':
                return self.handle_resource_link_launch(request, user, claims)
            elif message_type == 'LtiDeepLinkingRequest':
                return self.handle_deep_linking_launch(request, user, claims)
            else:
                return HttpResponse(f'Unsupported message type: {message_type}', status=400)
                
        except Exception as e:
            return HttpResponse(f'Launch error: {str(e)}', status=500)
    
    def handle_resource_link_launch(self, request, user, claims):
        """Handle regular resource link launch."""
        # Determine redirect based on user role and context
        custom_params = claims.get(
            'https://purl.imsglobal.org/spec/lti/claim/custom', {}
        )
        
        # Get competency from custom parameters
        competency_id = custom_params.get('competency_id')
        assessment_id = custom_params.get('assessment_id')
        
        if assessment_id:
            redirect_url = f'/dashboard/assessment/{assessment_id}/'
        elif competency_id:
            redirect_url = f'/dashboard/competency/{competency_id}/'
        else:
            redirect_url = '/dashboard/'
        
        # Add user role to redirect
        redirect_url += f'?role={user.role}&lti=1'
        
        return redirect(redirect_url)
    
    def handle_deep_linking_launch(self, request, user, claims):
        """Handle deep linking launch for content selection."""
        return render(request, 'lti/deep_linking.html', {
            'user': user,
            'claims': claims,
            'available_content': self.get_available_content(),
        })
    
    def get_available_content(self):
        """Get available content for deep linking."""
        # This would return available EduNova resources
        # that can be linked in Open edX courses
        return [
            {
                'type': 'ltiResourceLink',
                'title': 'Math Grade 5 - Number Operations',
                'url': 'https://your-domain.com/lti/launch/',
                'custom': {'competency_id': '1'},
            },
            {
                'type': 'ltiResourceLink',
                'title': 'English Grade 5 - Reading Comprehension',
                'url': 'https://your-domain.com/lti/launch/',
                'custom': {'competency_id': '2'},
            }
        ]

class LTIJWKSView(APIView):
    """JSON Web Key Set endpoint for LTI security."""
    permission_classes = []
    
    def get(self, request):
        # This would return the tool's public keys
        # In a real implementation, you'd load these from secure storage
        jwks = {
            "keys": [
                {
                    "kty": "RSA",
                    "alg": "RS256",
                    "use": "sig",
                    "kid": "edunova-2024",
                    "n": "your-rsa-modulus-here",
                    "e": "AQAB"
                }
            ]
        }
        return Response(jwks)

class LTIGradePassbackView(APIView):
    """Handle grade passback to LTI platform."""
    authentication_classes = [LTIAuthentication]
    
    def post(self, request):
        try:
            launch_id = request.data.get('launch_id')
            score = float(request.data.get('score', 0))
            max_score = float(request.data.get('max_score', 100))
            
            # Get launch record
            launch = LTILaunch.objects.get(launch_id=launch_id, user=request.user)
            
            # Create grade passback record
            grade_passback = LTIGradePassback.objects.create(
                launch=launch,
                score=score,
                max_score=max_score,
            )
            
            # Send grade to platform (implement actual passback logic)
            success = self.send_grade_to_platform(grade_passback)
            
            if success:
                grade_passback.status = 'success'
                grade_passback.save()
                return Response({'status': 'success'})
            else:
                grade_passback.status = 'failed'
                grade_passback.save()
                return Response({'status': 'failed'}, status=500)
                
        except Exception as e:
            return Response({'error': str(e)}, status=400)
    
    def send_grade_to_platform(self, grade_passback):
        """Send grade to LTI platform using Assignment and Grade Services."""
        # This would implement the actual AGS protocol
        # to send grades back to Open edX
        # For now, we'll just return True
        return True