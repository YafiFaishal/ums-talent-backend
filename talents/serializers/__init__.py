"""
Talent App Serializers
Import all serializers here for easy access
"""

# User & Authentication
from .user import (
    UserSerializer,
    RegisterSerializer,
    LoginSerializer
)

# Profile
from .profile import (
    ProfileSerializer,
    ProfileListSerializer,
    TalentListSerializer,
    TalentDetailSerializer
)

# Skills
from .skill import (
    SkillSerializer,
    SkillCreateSerializer
)

# Experiences
from .experience import (
    ExperienceSerializer,
    ExperienceCreateSerializer
)

# Make all serializers available when importing from serializers
__all__ = [
    # User
    'UserSerializer',
    'RegisterSerializer',
    'LoginSerializer',

    # Profile
    'ProfileSerializer',
    'ProfileListSerializer',
    'TalentListSerializer',
    'TalentDetailSerializer',

    # Skill
    'SkillSerializer',
    'SkillCreateSerializer',

    # Experience
    'ExperienceSerializer',
    'ExperienceCreateSerializer',
]
