import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import requests
from django.core.cache import cache
from .models import LTIPlatform

def validate_lti_jwt(id_token):
    """Validate LTI 1.3 JWT token."""
    try:
        # Decode header to get key ID
        header = jwt.get_unverified_header(id_token)
        kid = header.get('kid')
        alg = header.get('alg', 'RS256')
        
        # Get claims without verification to identify platform
        unverified_claims = jwt.decode(id_token, options={"verify_signature": False})
        issuer = unverified_claims.get('iss')
        
        # Get platform configuration
        platform = LTIPlatform.objects.get(issuer=issuer)
        
        # Get public key for verification
        public_key = get_platform_public_key(platform, kid)
        
        # Verify and decode JWT
        claims = jwt.decode(
            id_token,
            public_key,
            algorithms=[alg],
            audience=platform.client_id,
            issuer=issuer,
        )
        
        return claims
        
    except Exception as e:
        raise Exception(f"JWT validation failed: {str(e)}")

def get_platform_public_key(platform, kid=None):
    """Get platform's public key for JWT verification."""
    cache_key = f"lti_jwks_{platform.id}_{kid}"
    public_key = cache.get(cache_key)
    
    if not public_key:
        # Fetch JWKS from platform
        try:
            response = requests.get(platform.key_set_url, timeout=10)
            response.raise_for_status()
            jwks = response.json()
            
            # Find the right key
            for key in jwks.get('keys', []):
                if not kid or key.get('kid') == kid:
                    # Convert JWK to PEM format
                    public_key = jwt.algorithms.RSAAlgorithm.from_jwk(key)
                    cache.set(cache_key, public_key, 3600)  # Cache for 1 hour
                    break
            
            if not public_key:
                raise Exception(f"Public key with kid '{kid}' not found")
                
        except Exception as e:
            raise Exception(f"Failed to fetch platform public key: {str(e)}")
    
    return public_key

def generate_key_pair():
    """Generate RSA key pair for LTI tool."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )
    
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    return private_pem.decode(), public_pem.decode()

def create_deep_linking_response(platform, launch_data, selected_resources):
    """Create deep linking response JWT."""
    from datetime import datetime, timedelta
    
    # Load private key
    with open(platform.private_key_file, 'rb') as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None
        )
    
    now = datetime.utcnow()
    payload = {
        'iss': 'https://your-edunova-domain.com',
        'aud': platform.issuer,
        'exp': int((now + timedelta(minutes=5)).timestamp()),
        'iat': int(now.timestamp()),
        'nonce': launch_data.get('nonce'),
        'https://purl.imsglobal.org/spec/lti-dl/claim/content_items': selected_resources,
        'https://purl.imsglobal.org/spec/lti/claim/message_type': 'LtiDeepLinkingResponse',
        'https://purl.imsglobal.org/spec/lti/claim/version': '1.3.0',
        'https://purl.imsglobal.org/spec/lti-dl/claim/data': launch_data.get(
            'https://purl.imsglobal.org/spec/lti-dl/claim/deep_linking_settings', {}
        ).get('data', '')
    }
    
    return jwt.encode(payload, private_key, algorithm='RS256')
