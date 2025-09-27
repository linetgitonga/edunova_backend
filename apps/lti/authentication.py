from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth import get_user_model
from .utils import validate_lti_jwt
from .models import LTILaunch

User = get_user_model()

class LTIAuthentication(BaseAuthentication):
    """
    Authentication backend for LTI launches.
    """
    
    def authenticate(self, request):
        # Check if this is an LTI launch
        if not self.is_lti_request(request):
            return None
        
        # Get JWT token from request
        id_token = request.POST.get('id_token') or request.GET.get('id_token')
        if not id_token:
            return None
        
        try:
            # Validate JWT and extract claims
            claims = validate_lti_jwt(id_token)
            
            # Get or create user from LTI claims
            user = self.get_or_create_user(claims)
            
            # Create launch record
            launch = self.create_launch_record(user, claims)
            
            # Add launch to request for later use
            request.lti_launch = launch
            
            return (user, None)
            
        except Exception as e:
            raise AuthenticationFailed(f'LTI authentication failed: {str(e)}')
    
    def is_lti_request(self, request):
        """Check if request is an LTI launch."""
        return (
            'id_token' in request.POST or 
            'id_token' in request.GET or
            request.path.startswith('/lti/')
        )
    
    def get_or_create_user(self, claims):
        """Get or create user from LTI claims."""
        email = claims.get('email', '')
        given_name = claims.get('given_name', '')
        family_name = claims.get('family_name', '')
        lti_user_id = claims.get('sub', '')
        
        # Determine role from LTI roles
        roles = claims.get('https://purl.imsglobal.org/spec/lti/claim/roles', [])
        user_role = self.determine_user_role(roles)
        
        # Try to find existing user by email or LTI user ID
        user = None
        if email:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                pass
        
        if not user and lti_user_id:
            try:
                user = User.objects.get(openedx_user_id=lti_user_id)
            except User.DoesNotExist:
                pass
        
        # Create new user if not found
        if not user:
            username = email or f"lti_user_{lti_user_id}"
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=given_name,
                last_name=family_name,
                role=user_role,
                openedx_user_id=lti_user_id,
            )
        
        return user
    
    def determine_user_role(self, lti_roles):
        """Determine EduNova role from LTI roles."""
        role_mapping = {
            'http://purl.imsglobal.org/vocab/lis/v2/membership#Learner': 'student',
            'http://purl.imsglobal.org/vocab/lis/v2/membership#Instructor': 'teacher',
            'http://purl.imsglobal.org/vocab/lis/v2/membership#TeachingAssistant': 'teacher',
            'http://purl.imsglobal.org/vocab/lis/v2/membership#Administrator': 'admin',
        }
        
        for role in lti_roles:
            if role in role_mapping:
                return role_mapping[role]
        
        return 'student'  # Default role
    
    def create_launch_record(self, user, claims):
        """Create LTI launch record."""
        from .models import LTIResourceLink, LTIPlatform
        
        # Get platform
        issuer = claims.get('iss')
        platform = LTIPlatform.objects.get(issuer=issuer)
        
        # Get or create resource link
        resource_link_claim = claims.get(
            'https://purl.imsglobal.org/spec/lti/claim/resource_link', {}
        )
        context_claim = claims.get(
            'https://purl.imsglobal.org/spec/lti/claim/context', {}
        )
        
        resource_link, created = LTIResourceLink.objects.get_or_create(
            resource_link_id=resource_link_claim.get('id', ''),
            platform=platform,
            context_id=context_claim.get('id', ''),
            defaults={
                'context_title': context_claim.get('title', ''),
                'resource_title': resource_link_claim.get('title', ''),
                'resource_description': resource_link_claim.get('description', ''),
                'custom_parameters': claims.get(
                    'https://purl.imsglobal.org/spec/lti/claim/custom', {}
                )
            }
        )
        
        # Create launch record
        launch = LTILaunch.objects.create(
            user=user,
            resource_link=resource_link,
            launch_id=claims.get('nonce', ''),
            launch_data=claims,
            roles=claims.get('https://purl.imsglobal.org/spec/lti/claim/roles', [])
        )
        
        return launch
