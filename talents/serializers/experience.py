"""
Experience Serializers
"""
from rest_framework import serializers
from talents.models import Experience


class ExperienceSerializer(serializers.ModelSerializer):
    """Serializer untuk Experience - GET, PUT, DELETE"""

    class Meta:
        model = Experience
        fields = ['id', 'judul', 'deskripsi', 'tahun', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_tahun(self, value):
        """Validasi tahun (optional)"""
        import datetime
        current_year = datetime.datetime.now().year
        if value and (value < 1900 or value > current_year + 10):
            raise serializers.ValidationError(
                f"Tahun harus antara 1900 dan {current_year + 10}"
            )
        return value


class ExperienceCreateSerializer(serializers.ModelSerializer):
    """Serializer khusus untuk CREATE experience"""

    class Meta:
        model = Experience
        fields = ['judul', 'deskripsi', 'tahun']

    def validate_tahun(self, value):
        """Validasi tahun"""
        import datetime
        current_year = datetime.datetime.now().year
        if value and (value < 1900 or value > current_year + 10):
            raise serializers.ValidationError(
                f"Tahun harus antara 1900 dan {current_year + 10}"
            )
        return value
