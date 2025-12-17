"""
Skill Serializers
"""
from rest_framework import serializers
from talents.models import Skill


class SkillSerializer(serializers.ModelSerializer):
    """Serializer untuk Skill - GET, PUT, DELETE"""

    class Meta:
        model = Skill
        fields = ['id', 'nama_skill', 'level', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_level(self, value):
        """Validasi level hanya Beginner, Intermediate, Expert, Mahir"""
        allowed_levels = ['Beginner', 'Intermediate', 'Expert', 'Mahir']
        if value not in allowed_levels:
            raise serializers.ValidationError(
                f"Level must be one of: {', '.join(allowed_levels)}"
            )
        return value


class SkillCreateSerializer(serializers.ModelSerializer):
    """Serializer khusus untuk CREATE skill"""

    class Meta:
        model = Skill
        fields = ['nama_skill', 'level']

    def validate_level(self, value):
        """Validasi level"""
        allowed_levels = ['Beginner', 'Intermediate', 'Expert', 'Mahir']
        if value not in allowed_levels:
            raise serializers.ValidationError(
                f"Level must be one of: {', '.join(allowed_levels)}"
            )
        return value

    def validate(self, data):
        """Validasi duplikat skill per profile"""
        # Get profile from context (set in view)
        profile = self.context.get('profile')

        if profile and Skill.objects.filter(
            profile=profile,
            nama_skill__iexact=data['nama_skill']
        ).exists():
            raise serializers.ValidationError(
                {'nama_skill': 'Skill ini sudah ada di profil kamu.'}
            )
        return data
