import os
from PIL import Image as PILImage
from io import BytesIO
import qrcode
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from django.utils import timezone
import io
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from .services.cv_generator import generate_cv_pdf
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework import viewsets, permissions, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.db.models import Q
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from .models import Profile, Skill, Experience
from talents.serializers import (
    # User & Auth
    UserSerializer,
    RegisterSerializer,
    LoginSerializer,

    # Profile
    ProfileSerializer,
    ProfileListSerializer,
    TalentListSerializer,
    TalentDetailSerializer,

    # Skills
    SkillSerializer,
    SkillCreateSerializer,

    # Experiences
    ExperienceSerializer,
)


# ========================================
# AUTHENTICATION VIEWS
# ========================================

class JWTRegisterView(generics.CreateAPIView):
    """Register dengan JWT token"""
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        return Response({
            'message': 'Registrasi berhasil!',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class JWTLoginView(APIView):
    """Login dengan JWT token"""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        # Authenticate user
        user = authenticate(username=username, password=password)

        if user is None:
            return Response({
                'error': 'Username atau password salah!'
            }, status=status.HTTP_401_UNAUTHORIZED)

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        # Get profile data
        try:
            profile = Profile.objects.get(user=user)
            profile_data = {
                'id': profile.id,
                'nama': profile.nama,
                'nim': profile.nim,
                'prodi': profile.prodi,
                'angkatan': profile.angkatan,
                'email': profile.kontak_email,
                'bio': profile.bio,
                'github': profile.github or '',
                'phone': profile.phone or '',
            }
        except Profile.DoesNotExist:
            profile_data = None

        return Response({
            'message': 'Login berhasil!',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
            },
            'profile': profile_data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)


# ========================================
# DASHBOARD VIEW
# ========================================

class DashboardView(APIView):
    """Dashboard untuk user yang sedang login"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        try:
            # Ambil profile user yang sedang login
            profile = Profile.objects.get(user=request.user)

            # Ambil skills
            skills = Skill.objects.filter(profile=profile)
            skills_list = [{
                'id': s.id,
                'nama': s.nama_skill,
                'level': s.level
            } for s in skills]

            # Ambil experiences
            experiences = Experience.objects.filter(
                profile=profile).order_by('-tahun')
            experiences_list = [{
                'id': e.id,
                'judul': e.judul,
                'deskripsi': e.deskripsi,
                'tahun': e.tahun
            } for e in experiences]

            # Get foto URL safely
            try:
                foto_url = profile.foto.url if profile.foto else None
            except:
                foto_url = None

            return Response({
                'id': profile.id,
                'nama_lengkap': profile.nama,
                'nim': profile.nim,
                'prodi': profile.prodi,
                'angkatan': profile.angkatan,
                'email': profile.kontak_email,
                'bio': profile.bio or '',
                'instagram': profile.instagram or '',
                'linkedin': profile.linkedin or '',
                'github': profile.github or '',
                'phone': profile.phone or '',
                'foto': foto_url,
                'skills': skills_list,
                'experiences': experiences_list,
                'user': {
                    'id': request.user.id,
                    'username': request.user.username,
                    'email': request.user.email
                }
            }, status=status.HTTP_200_OK)

        except Profile.DoesNotExist:
            return Response({
                'error': 'Profile tidak ditemukan. Silakan lengkapi profile Anda.'
            }, status=status.HTTP_404_NOT_FOUND)


# ========================================
# AUTHENTICATED USER PROFILE API
# ========================================

@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([permissions.IsAuthenticated])
def profile_view(request):
    """
    API untuk get/update profile user yang login + UPLOAD FOTO
    GET: Ambil profile data
    PUT/PATCH: Update profile + upload foto
    """
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        return Response({
            'error': 'Profile not found'
        }, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        # Return profile data
        skills = []
        try:
            skills_objs = Skill.objects.filter(profile=profile)
            skills = [{'nama_skill': s.nama_skill, 'level': s.level}
                      for s in skills_objs]
        except:
            pass

        # Get foto URL safely
        try:
            foto_url = profile.foto.url if profile.foto else None
        except:
            foto_url = None

        return Response({
            'id': profile.id,
            'nama_lengkap': profile.nama,
            'nim': profile.nim,
            'prodi': profile.prodi,
            'angkatan': profile.angkatan,
            'email': profile.kontak_email,
            'bio': profile.bio or '',
            'instagram': profile.instagram or '',
            'linkedin': profile.linkedin or '',
            'github': profile.github or '',
            'phone': profile.phone or '',
            'foto': foto_url,
            'skills': skills
        }, status=status.HTTP_200_OK)

    elif request.method in ['PUT', 'PATCH']:
        # Update profile data + HANDLE FILE UPLOAD

        print("=" * 50)
        print("🔥 UPDATE PROFILE REQUEST")
        print(f"📝 Data: {request.data}")
        print(f"📁 Files: {request.FILES}")
        print("=" * 50)

        # Update text fields
        if 'nama_lengkap' in request.data:
            profile.nama = request.data['nama_lengkap']
            print(f"✅ Updated nama: {profile.nama}")

        if 'prodi' in request.data:
            profile.prodi = request.data['prodi']
            print(f"✅ Updated prodi: {profile.prodi}")

        if 'angkatan' in request.data:
            profile.angkatan = request.data['angkatan']
            print(f"✅ Updated angkatan: {profile.angkatan}")

        if 'email' in request.data:
            profile.kontak_email = request.data['email']
            print(f"✅ Updated email: {profile.kontak_email}")

        if 'bio' in request.data:
            profile.bio = request.data['bio']
            print(f"✅ Updated bio: {profile.bio[:50]}...")

        if 'instagram' in request.data:
            profile.instagram = request.data['instagram']
            print(f"✅ Updated instagram: {profile.instagram}")

        if 'linkedin' in request.data:
            profile.linkedin = request.data['linkedin']
            print(f"✅ Updated linkedin: {profile.linkedin}")

        if 'github' in request.data:
            profile.github = request.data['github']
            print(f"✅ Updated github: {profile.github}")

        if 'phone' in request.data:
            profile.phone = request.data['phone']
            print(f"✅ Updated phone: {profile.phone}")

        # HANDLE FOTO UPLOAD
        if 'foto' in request.FILES:
            foto_file = request.FILES['foto']
            print(f"📸 New photo received: {foto_file.name}")
            print(f"📊 File size: {foto_file.size} bytes")
            print(f"🎨 Content type: {foto_file.content_type}")

            # Delete old photo if exists
            if profile.foto:
                try:
                    old_foto = profile.foto.path
                    profile.foto.delete(save=False)
                    print(f"🗑️ Deleted old photo: {old_foto}")
                except Exception as e:
                    print(f"⚠️ Could not delete old photo: {e}")

            # Save new photo
            profile.foto = foto_file
            print(f"✅ New photo assigned: {foto_file.name}")

        # Save profile
        try:
            profile.save()
            print(f"💾 Profile saved successfully!")

            # Get foto URL safely
            try:
                foto_url = profile.foto.url if profile.foto else None
                print(f"🖼️ Photo URL: {foto_url}")
            except Exception as e:
                foto_url = None
                print(f"⚠️ Could not get photo URL: {e}")

            print("=" * 50)

            return Response({
                'message': 'Profile updated successfully',
                'id': profile.id,
                'nama_lengkap': profile.nama,
                'nim': profile.nim,
                'prodi': profile.prodi,
                'angkatan': profile.angkatan,
                'email': profile.kontak_email,
                'bio': profile.bio,
                'instagram': profile.instagram or '',
                'linkedin': profile.linkedin or '',
                'github': profile.github or '',
                'phone': profile.phone or '',
                'foto': foto_url
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print(f"❌ Error saving profile: {e}")
            print("=" * 50)
            return Response({
                'error': f'Failed to save profile: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_profile_photo(request):
    """
    Hapus foto profile user yang sedang login
    """
    try:
        profile = request.user.profile

        # Cek apakah ada foto
        if not profile.foto:
            return Response({
                'error': 'Tidak ada foto untuk dihapus'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Hapus file foto dari storage
        if profile.foto:
            profile.foto.delete(save=False)

        # Set foto ke None
        profile.foto = None
        profile.save()

        return Response({
            'message': 'Foto berhasil dihapus!'
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ========================================
# SKILLS CRUD API
# ========================================

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def skills_list_create(request):
    """
    GET: List all skills for logged-in user
    POST: Create new skill for logged-in user
    """
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        skills = Skill.objects.filter(profile=profile).order_by('-created_at')
        skills_data = [{
            'id': s.id,
            'nama_skill': s.nama_skill,
            'level': s.level,
            'created_at': s.created_at
        } for s in skills]

        return Response({
            'count': len(skills_data),
            'results': skills_data
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        nama_skill = request.data.get('nama_skill', '').strip()
        level = request.data.get('level', 'Intermediate').strip()

        # Validasi
        if not nama_skill:
            return Response(
                {'error': 'Nama skill wajib diisi'},
                status=status.HTTP_400_BAD_REQUEST
            )

        allowed_levels = ['Beginner', 'Intermediate', 'Expert']
        if level not in allowed_levels:
            return Response(
                {'error': f'Level harus salah satu dari: {", ".join(allowed_levels)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create skill
        skill = Skill.objects.create(
            profile=profile,
            nama_skill=nama_skill,
            level=level
        )

        return Response({
            'id': skill.id,
            'nama_skill': skill.nama_skill,
            'level': skill.level,
            'created_at': skill.created_at,
            'message': 'Skill berhasil ditambahkan'
        }, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def skill_detail(request, skill_id):
    """
    GET: Get single skill
    PUT/PATCH: Update skill
    DELETE: Delete skill
    """
    try:
        profile = Profile.objects.get(user=request.user)
        skill = Skill.objects.get(id=skill_id, profile=profile)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Skill.DoesNotExist:
        return Response(
            {'error': 'Skill tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        return Response({
            'id': skill.id,
            'nama_skill': skill.nama_skill,
            'level': skill.level,
            'created_at': skill.created_at
        }, status=status.HTTP_200_OK)

    elif request.method in ['PUT', 'PATCH']:
        nama_skill = request.data.get('nama_skill', skill.nama_skill).strip()
        level = request.data.get('level', skill.level).strip()

        # Validasi
        if not nama_skill:
            return Response(
                {'error': 'Nama skill wajib diisi'},
                status=status.HTTP_400_BAD_REQUEST
            )

        allowed_levels = ['Beginner', 'Intermediate', 'Expert']
        if level not in allowed_levels:
            return Response(
                {'error': f'Level harus salah satu dari: {", ".join(allowed_levels)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update skill
        skill.nama_skill = nama_skill
        skill.level = level
        skill.save()

        return Response({
            'id': skill.id,
            'nama_skill': skill.nama_skill,
            'level': skill.level,
            'created_at': skill.created_at,
            'message': 'Skill berhasil diupdate'
        }, status=status.HTTP_200_OK)

    elif request.method == 'DELETE':
        skill_name = skill.nama_skill
        skill.delete()

        return Response({
            'message': f'Skill "{skill_name}" berhasil dihapus'
        }, status=status.HTTP_200_OK)


# ========================================
# EXPERIENCE CRUD API
# ========================================

@api_view(['GET', 'POST'])
@permission_classes([permissions.IsAuthenticated])
def experiences_list_create(request):
    """
    GET: List all experiences for logged-in user
    POST: Create new experience for logged-in user
    """
    try:
        profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        experiences = Experience.objects.filter(
            profile=profile).order_by('-tahun')
        experiences_data = [{
            'id': e.id,
            'judul': e.judul,
            'deskripsi': e.deskripsi,
            'tahun': e.tahun,
            'created_at': e.created_at
        } for e in experiences]

        return Response({
            'count': len(experiences_data),
            'results': experiences_data
        }, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        judul = request.data.get('judul', '').strip()
        deskripsi = request.data.get('deskripsi', '').strip()
        tahun = request.data.get('tahun', '').strip()

        # Validasi
        if not judul or not tahun:
            return Response(
                {'error': 'Judul dan tahun wajib diisi'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create experience
        experience = Experience.objects.create(
            profile=profile,
            judul=judul,
            deskripsi=deskripsi,
            tahun=tahun
        )

        return Response({
            'id': experience.id,
            'judul': experience.judul,
            'deskripsi': experience.deskripsi,
            'tahun': experience.tahun,
            'created_at': experience.created_at,
            'message': 'Experience berhasil ditambahkan'
        }, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([permissions.IsAuthenticated])
def experience_detail(request, experience_id):
    """
    GET: Get single experience
    PUT/PATCH: Update experience
    DELETE: Delete experience
    """
    try:
        profile = Profile.objects.get(user=request.user)
        experience = Experience.objects.get(id=experience_id, profile=profile)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Experience.DoesNotExist:
        return Response(
            {'error': 'Experience tidak ditemukan'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        return Response({
            'id': experience.id,
            'judul': experience.judul,
            'deskripsi': experience.deskripsi,
            'tahun': experience.tahun,
            'created_at': experience.created_at
        }, status=status.HTTP_200_OK)

    elif request.method in ['PUT', 'PATCH']:
        judul = request.data.get('judul', experience.judul).strip()
        deskripsi = request.data.get('deskripsi', experience.deskripsi).strip()
        tahun = request.data.get('tahun', experience.tahun).strip()

        # Validasi
        if not judul or not tahun:
            return Response(
                {'error': 'Judul dan tahun wajib diisi'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Update experience
        experience.judul = judul
        experience.deskripsi = deskripsi
        experience.tahun = tahun
        experience.save()

        return Response({
            'id': experience.id,
            'judul': experience.judul,
            'deskripsi': experience.deskripsi,
            'tahun': experience.tahun,
            'created_at': experience.created_at,
            'message': 'Experience berhasil diupdate'
        }, status=status.HTTP_200_OK)

    elif request.method == 'DELETE':
        experience_title = experience.judul
        experience.delete()

        return Response({
            'message': f'Experience "{experience_title}" berhasil dihapus'
        }, status=status.HTTP_200_OK)


# ========================================
# PUBLIC API - LIST & DETAIL TALENTS
# ========================================

@api_view(['GET'])
@permission_classes([AllowAny])
def public_talents_list(request):
    """
    API list talents dengan SKILLS tampil di homepage
    Support search by skill & experience, dan include skills di response
    """
    talents = Profile.objects.filter(is_active=True).select_related(
        'user').prefetch_related('skills', 'experiences')

    # Search by nama, prodi, angkatan, SKILL, atau EXPERIENCE
    search = request.GET.get('search', None)
    if search:
        talents = talents.filter(
            Q(nama__icontains=search) |
            Q(prodi__icontains=search) |
            Q(angkatan__icontains=search) |
            Q(skills__nama_skill__icontains=search) |
            Q(experiences__judul__icontains=search)
        ).distinct()

    # Filter by prodi
    prodi = request.GET.get('prodi', None)
    if prodi:
        talents = talents.filter(prodi__icontains=prodi)

    # Filter by angkatan
    angkatan = request.GET.get('angkatan', None)
    if angkatan:
        talents = talents.filter(angkatan=angkatan)

    # Filter by skill
    skill = request.GET.get('skill', None)
    if skill:
        talents = talents.filter(
            skills__nama_skill__icontains=skill).distinct()

    # Order by created_at descending
    talents = talents.order_by('-created_at')

    # Limit untuk homepage
    limit = request.GET.get('limit', None)
    if limit:
        talents = talents[:int(limit)]

    # Serialize data dengan skills
    data = []
    for profile in talents:
        # Get foto URL safely
        try:
            foto_url = profile.foto.url if profile.foto else None
        except:
            foto_url = None

        # Ambil skills (limit 3 untuk card)
        skills = Skill.objects.filter(profile=profile)[:3]
        skills_list = [{
            'id': s.id,
            'nama_skill': s.nama_skill,
            'level': s.level
        } for s in skills]

        data.append({
            'id': profile.id,
            'nama': profile.nama,
            'prodi': profile.prodi,
            'angkatan': profile.angkatan,
            'foto': foto_url,
            'skills': skills_list,
        })

    return Response({
        'count': len(data),
        'results': data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_talent_detail(request, pk):
    """
    API untuk detail talenta (public) dengan GITHUB & PHONE
    """
    try:
        profile = Profile.objects.get(id=pk, is_active=True)
    except Profile.DoesNotExist:
        return Response({
            'error': 'Talent not found'
        }, status=status.HTTP_404_NOT_FOUND)

    # Ambil skills
    skills = Skill.objects.filter(profile=profile)
    skills_list = [{
        'id': s.id,
        'nama_skill': s.nama_skill,
        'level': s.level,
        'created_at': s.created_at
    } for s in skills]

    # Ambil experiences
    experiences = Experience.objects.filter(profile=profile).order_by('-tahun')
    experiences_list = [{
        'id': e.id,
        'judul': e.judul,
        'deskripsi': e.deskripsi,
        'tahun': e.tahun
    } for e in experiences]

    # Get foto URL safely
    try:
        foto_url = profile.foto.url if profile.foto else None
    except:
        foto_url = None

    # RETURN DATA LENGKAP dengan GITHUB & PHONE
    data = {
        'id': profile.id,
        'nama': profile.nama,
        'nim': profile.nim,
        'prodi': profile.prodi,
        'angkatan': profile.angkatan,
        'bio': profile.bio or '',
        'email': profile.kontak_email,
        'instagram': profile.instagram or '',
        'linkedin': profile.linkedin or '',
        'github': profile.github or '',
        'phone': profile.phone or '',
        'foto': foto_url,
        'skills': skills_list,
        'experiences': experiences_list,
        'created_at': profile.created_at
    }

    return Response(data, status=status.HTTP_200_OK)


# ============================================
# 🔥 CV DOWNLOAD - PUBLIC ACCESS (NO AUTH)
# ============================================


@api_view(['GET'])
@permission_classes([AllowAny])
def download_public_cv_pdf(request, talent_id):
    """
    📥 Download CV PDF - PUBLIC ACCESS (Tanpa Login)

    Endpoint: GET /api/talents/cv/download/{talent_id}/
    Auth: ❌ TIDAK PERLU LOGIN!

    Response: MODERN PDF with colors, progress bars, and styling!
    """
    try:
        # Get profile data
        profile = get_object_or_404(Profile, id=talent_id)
        user = profile.user

        print("=" * 50)
        print("🔥 MODERN CV GENERATOR CALLED!")
        print(f"📝 Profile: {profile.nama}")
        print(f"🎓 NIM: {profile.nim}")
        print("=" * 50)

        # 🚀 PAKAI FUNCTION DARI cv_generator.py (MODERN!)
        pdf_buffer = generate_cv_pdf(profile)

        # Log download (optional)
        try:
            log_download(profile, request)
        except Exception as e:
            print(f"⚠️ Log download failed: {e}")

        # Create response
        full_name = profile.nama or user.username
        response = HttpResponse(content_type='application/pdf')
        filename = f"CV_{full_name.replace(' ', '_')}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        response.write(pdf_buffer.getvalue())

        print("✅ PDF generated successfully!")
        print("=" * 50)

        return response

    except Profile.DoesNotExist:
        return Response(
            {'error': 'Talent profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        import traceback
        print(f"❌ ERROR: {str(e)}")
        print(traceback.format_exc())

        return Response(
            {'error': f'Error generating PDF: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


def log_download(profile, request):
    """
    Log CV download activity (optional)
    """
    try:
        from .models import CVDownloadLog

        # Get IP address
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_address = x_forwarded_for.split(',')[0]
        else:
            ip_address = request.META.get('REMOTE_ADDR')

        # Get user agent
        user_agent = request.META.get('HTTP_USER_AGENT', 'Unknown')

        # Create log
        CVDownloadLog.objects.create(
            profile=profile,
            ip_address=ip_address,
            user_agent=user_agent,
            downloaded_at=timezone.now()
        )
        print(f"✅ Download logged from IP: {ip_address}")
    except Exception as e:
        print(f"⚠️ Failed to log download: {str(e)}")

# ========================================
# VIEWSETS (untuk admin/authenticated)
# ========================================


class RegisterViewSet(viewsets.ViewSet):
    """ViewSet untuk register user baru"""
    permission_classes = [permissions.AllowAny]

    def create(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # Auto create profile untuk user baru
            Profile.objects.create(
                user=user,
                nama=request.data.get('nama', user.username),
                kontak_email=request.data.get('email', user.email)
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class ProfileViewSet(viewsets.ModelViewSet):
    """ViewSet untuk Profile"""
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)

    def perform_update(self, serializer):
        serializer.save()


class PublicProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet untuk public view"""
    serializer_class = ProfileListSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Profile.objects.filter(is_active=True)

    def retrieve(self, request, pk=None):
        profile = self.get_object()
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)


class SkillViewSet(viewsets.ModelViewSet):
    """ViewSet untuk Skill"""
    serializer_class = SkillSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Skill.objects.filter(profile__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(profile=self.request.user.profile)

    def perform_destroy(self, instance):
        if instance.profile.user != self.request.user:
            return Response(
                {'detail': 'Kamu tidak boleh menghapus data ini.'},
                status=status.HTTP_403_FORBIDDEN
            )
        instance.delete()


class ExperienceViewSet(viewsets.ModelViewSet):
    """ViewSet untuk Experience"""
    serializer_class = ExperienceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Experience.objects.filter(profile__user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(profile=self.request.user.profile)

    def perform_destroy(self, instance):
        if instance.profile.user != self.request.user:
            return Response(
                {'detail': 'Kamu tidak boleh menghapus data ini.'},
                status=status.HTTP_403_FORBIDDEN
            )
        instance.delete()

# ========================================
# 🔥 ADMIN LOGIN API
# ========================================


@api_view(['POST'])
@permission_classes([AllowAny])
def admin_login(request):
    """
    Admin login endpoint
    Accepts: username and password
    Returns: token and user data if user is staff

    POST /api/admin/login/
    Body: {
        "username": "test2",
        "password": "test2"
    }
    """
    username = request.data.get('username')
    password = request.data.get('password')

    # Validasi input
    if not username or not password:
        return Response({
            'error': 'Username dan password harus diisi'
        }, status=status.HTTP_400_BAD_REQUEST)

    # Authenticate user
    user = authenticate(username=username, password=password)

    if user is None:
        return Response({
            'error': 'Username atau password salah'
        }, status=status.HTTP_401_UNAUTHORIZED)

    # Check if user is staff/admin
    if not user.is_staff:
        return Response({
            'error': 'Anda bukan admin'
        }, status=status.HTTP_403_FORBIDDEN)

    # Generate JWT tokens untuk admin
    refresh = RefreshToken.for_user(user)

    return Response({
        'message': 'Login admin berhasil!',
        'token': str(refresh.access_token),  # Access token
        'refresh': str(refresh),              # Refresh token
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
        }
    }, status=status.HTTP_200_OK)

# ========================================
# 🔥 ADMIN - MANAGE STUDENTS API
# ========================================


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_list_students(request):
    """
    Admin: List all students (profiles)
    Support search & filter
    """
    # Check if user is admin
    if not request.user.is_staff:
        return Response(
            {'error': 'Only admin can access this'},
            status=status.HTTP_403_FORBIDDEN
        )

    # Get all profiles
    profiles = Profile.objects.all().select_related('user')

    # Search by name, nim, prodi
    search = request.GET.get('search', None)
    if search:
        profiles = profiles.filter(
            Q(nama__icontains=search) |
            Q(nim__icontains=search) |
            Q(prodi__icontains=search)
        )

    # Filter by prodi
    prodi = request.GET.get('prodi', None)
    if prodi:
        profiles = profiles.filter(prodi__icontains=prodi)

    # Filter by angkatan
    angkatan = request.GET.get('angkatan', None)
    if angkatan:
        profiles = profiles.filter(angkatan=angkatan)

    # Filter by status (active/inactive)
    status_filter = request.GET.get('status', None)
    if status_filter:
        is_active = status_filter.lower() == 'active'
        profiles = profiles.filter(is_active=is_active)

    # Order by created_at
    profiles = profiles.order_by('-created_at')

    # Serialize
    data = []
    for profile in profiles:
        try:
            foto_url = profile.foto.url if profile.foto else None
        except:
            foto_url = None

        data.append({
            'id': profile.id,
            'user_id': profile.user.id,
            'username': profile.user.username,
            'nama': profile.nama,
            'nim': profile.nim,
            'prodi': profile.prodi,
            'angkatan': profile.angkatan,
            'email': profile.kontak_email,
            'foto': foto_url,
            'is_active': profile.is_active,
            'created_at': profile.created_at,
        })

    return Response({
        'count': len(data),
        'results': data
    }, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def admin_toggle_student_status(request, profile_id):
    """
    Admin: Activate/Deactivate student profile
    """
    # Check if user is admin
    if not request.user.is_staff:
        return Response(
            {'error': 'Only admin can access this'},
            status=status.HTTP_403_FORBIDDEN
        )

    try:
        profile = Profile.objects.get(id=profile_id)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Toggle status
    profile.is_active = not profile.is_active
    profile.save()

    status_text = "activated" if profile.is_active else "deactivated"

    return Response({
        'message': f'Profile "{profile.nama}" has been {status_text}',
        'id': profile.id,
        'nama': profile.nama,
        'is_active': profile.is_active
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_dashboard_stats(request):
    """
    Get dashboard statistics for admin
    """
    # Check if user is admin/staff
    if not (request.user.is_staff or request.user.is_superuser):
        return Response({
            'error': 'Admin access required'
        }, status=status.HTTP_403_FORBIDDEN)

    # Calculate stats
    from talents.models import Profile, Skill

    total_talents = Profile.objects.count()
    active_talents = Profile.objects.filter(is_active=True).count()
    inactive_talents = Profile.objects.filter(is_active=False).count()
    total_skills = Skill.objects.count()

    return Response({
        'totalTalents': total_talents,
        'activeTalents': active_talents,
        'inactiveTalents': inactive_talents,
        'totalSkills': total_skills,
    }, status=status.HTTP_200_OK)
