"""
User & Authentication Serializers
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from talents.models import Profile


class UserSerializer(serializers.ModelSerializer):
    """Serializer untuk User (basic info)"""

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer untuk Register (dengan Profile creation)"""

    password = serializers.CharField(write_only=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, min_length=6)

    # Data tambahan untuk Profile
    nama = serializers.CharField(max_length=255)
    nim = serializers.CharField(max_length=50)
    prodi = serializers.CharField(max_length=100)
    angkatan = serializers.CharField(max_length=4)
    email = serializers.EmailField()

    class Meta:
        model = User
        fields = [
            'username', 'password', 'password_confirm',
            'nama', 'nim', 'prodi', 'angkatan', 'email'
        ]

    def validate(self, data):
        # Validasi password match
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError(
                {"password": "Password tidak cocok!"}
            )

        # Validasi username unique
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError(
                {"username": "Username sudah digunakan!"}
            )

        # Validasi NIM unique
        if Profile.objects.filter(nim=data['nim']).exists():
            raise serializers.ValidationError(
                {"nim": "NIM sudah terdaftar!"}
            )

        return data

    def create(self, validated_data):
        # Ambil data profile
        nama = validated_data.pop('nama')
        nim = validated_data.pop('nim')
        prodi = validated_data.pop('prodi')
        angkatan = validated_data.pop('angkatan')
        email = validated_data.pop('email')
        validated_data.pop('password_confirm')

        # Create User
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=email
        )

        # Create Profile
        Profile.objects.create(
            user=user,
            nama=nama,
            nim=nim,
            prodi=prodi,
            angkatan=angkatan,
            kontak_email=email,
            bio=f"Mahasiswa {prodi} angkatan {angkatan}"
        )

        return user


class LoginSerializer(serializers.Serializer):
    """Serializer untuk Login"""

    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
