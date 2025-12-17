"""
Profile Serializers
"""
from rest_framework import serializers
from talents.models import Profile
from .skill import SkillSerializer
from .experience import ExperienceSerializer


class ProfileSerializer(serializers.ModelSerializer):
    """Serializer untuk Profile dengan nested skills & experiences"""

    # Explicit foto field
    foto = serializers.ImageField(
        required=False,
        allow_null=True,
        use_url=True
    )

    skills = SkillSerializer(many=True, read_only=True)
    experiences = ExperienceSerializer(many=True, read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Profile
        fields = [
            'id', 'username', 'nama', 'nim', 'prodi', 'angkatan', 'bio',
            'foto', 'kontak_email', 'instagram', 'linkedin',
            'github', 'phone',  # ✅ NEW FIELDS
            'is_active', 'created_at', 'updated_at',
            'skills', 'experiences'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def update(self, instance, validated_data):
        """Custom update untuk handle foto upload"""
        # Update text fields
        instance.nama = validated_data.get('nama', instance.nama)
        instance.nim = validated_data.get('nim', instance.nim)
        instance.prodi = validated_data.get('prodi', instance.prodi)
        instance.angkatan = validated_data.get('angkatan', instance.angkatan)
        instance.kontak_email = validated_data.get(
            'kontak_email', instance.kontak_email)
        instance.bio = validated_data.get('bio', instance.bio)
        instance.instagram = validated_data.get(
            'instagram', instance.instagram)
        instance.linkedin = validated_data.get('linkedin', instance.linkedin)
        instance.github = validated_data.get('github', instance.github)  # NEW
        instance.phone = validated_data.get('phone', instance.phone)      # NEW
        instance.is_active = validated_data.get(
            'is_active', instance.is_active)

        # Handle foto upload
        if 'foto' in validated_data:
            # Delete old photo if exists
            if instance.foto:
                try:
                    instance.foto.delete(save=False)
                except Exception as e:
                    print(f"⚠️ Could not delete old photo: {e}")

            # Save new photo
            instance.foto = validated_data.get('foto')

        instance.save()
        return instance

    def to_representation(self, instance):
        """Safe foto URL handling"""
        representation = super().to_representation(instance)

        try:
            if instance.foto:
                representation['foto'] = instance.foto.url
            else:
                representation['foto'] = None
        except:
            representation['foto'] = None

        return representation


class ProfileListSerializer(serializers.ModelSerializer):
    """Serializer untuk list profiles (public view)"""

    foto = serializers.ImageField(
        required=False, allow_null=True, use_url=True)
    skills_count = serializers.SerializerMethodField()

    class Meta:
        model = Profile
        fields = [
            'id', 'nama', 'prodi', 'angkatan',
            'bio', 'foto', 'skills_count', 'created_at'
        ]

    def get_skills_count(self, obj):
        return obj.skills.count()

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        try:
            representation['foto'] = instance.foto.url if instance.foto else None
        except:
            representation['foto'] = None
        return representation


class TalentListSerializer(serializers.ModelSerializer):
    """Untuk public talent list (ringkas)"""

    foto = serializers.ImageField(
        required=False, allow_null=True, use_url=True)

    class Meta:
        model = Profile
        fields = ['id', 'nama', 'prodi', 'angkatan', 'foto']

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        try:
            representation['foto'] = instance.foto.url if instance.foto else None
        except:
            representation['foto'] = None
        return representation


class TalentDetailSerializer(serializers.ModelSerializer):
    """Untuk public talent detail (lengkap)"""

    foto = serializers.ImageField(
        required=False, allow_null=True, use_url=True)
    skills = SkillSerializer(many=True, read_only=True)
    experiences = ExperienceSerializer(many=True, read_only=True)

    class Meta:
        model = Profile
        fields = [
            'id', 'nama', 'nim', 'kontak_email',
            'prodi', 'angkatan', 'bio', 'foto',
            'instagram', 'linkedin', 'github', 'phone',  # ✅ NEW
            'skills', 'experiences'
        ]

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        try:
            representation['foto'] = instance.foto.url if instance.foto else None
        except:
            representation['foto'] = None
        return representation
