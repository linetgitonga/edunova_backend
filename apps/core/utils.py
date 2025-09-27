import hashlib
import secrets
import string
from typing import Optional, List, Dict, Any
from django.core.cache import cache
from django.utils.text import slugify

def generate_secure_token(length: int = 32) -> str:
    """Generate a cryptographically secure random token."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def generate_cache_key(prefix: str, *args) -> str:
    """Generate a consistent cache key."""
    key_string = f"{prefix}:{':'.join(map(str, args))}"
    return hashlib.md5(key_string.encode()).hexdigest()

def cache_result(timeout: int = 3600):
    """Decorator to cache function results."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            cache_key = generate_cache_key(func.__name__, *args, **kwargs)
            result = cache.get(cache_key)
            if result is None:
                result = func(*args, **kwargs)
                cache.set(cache_key, result, timeout)
            return result
        return wrapper
    return decorator

class CompetencyCodeValidator:
    """Validator for CBC competency codes."""
    
    @staticmethod
    def is_valid_code(code: str) -> bool:
        """
        Validate CBC competency code format.
        Expected format: SUBJ.GRADE.STRAND.OUTCOME
        Example: MATH.5.NUM.1
        """
        import re
        pattern = r'^[A-Z]{2,4}\.\d+\.[A-Z]{2,5}\.\d+$'
        return bool(re.match(pattern, code))
    
    @staticmethod
    def parse_code(code: str) -> Optional[Dict[str, str]]:
        """Parse competency code into components."""
        if not CompetencyCodeValidator.is_valid_code(code):
            return None
        
        parts = code.split('.')
        return {
            'subject': parts[0],
            'grade': parts[1],
            'strand': parts[2],
            'outcome': parts[3]
        }

class LearningStyleDetector:
    """Utility class for detecting learning styles from user behavior."""
    
    STYLE_WEIGHTS = {
        'visual': {
            'video_time': 0.4,
            'image_interactions': 0.3,
            'diagram_views': 0.3
        },
        'auditory': {
            'audio_time': 0.5,
            'voice_interactions': 0.3,
            'discussion_participation': 0.2
        },
        'kinesthetic': {
            'interactive_time': 0.4,
            'simulation_usage': 0.3,
            'hands_on_activities': 0.3
        },
        'reading_writing': {
            'text_reading_time': 0.4,
            'note_taking': 0.3,
            'text_quiz_preference': 0.3
        }
    }
    
    @staticmethod
    def detect_style(user_behavior_data: Dict[str, float]) -> str:
        """Detect learning style based on user behavior data."""
        style_scores = {}
        
        for style, weights in LearningStyleDetector.STYLE_WEIGHTS.items():
            score = 0
            for behavior, weight in weights.items():
                if behavior in user_behavior_data:
                    score += user_behavior_data[behavior] * weight
            style_scores[style] = score
        
        return max(style_scores, key=style_scores.get)