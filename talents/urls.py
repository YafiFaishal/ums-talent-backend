from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    # Auth & Dashboard
    JWTRegisterView,
    JWTLoginView,
    DashboardView,

    # Profile Management
    profile_view,
    delete_profile_photo,

    # Skills CRUD
    skills_list_create,
    skill_detail,

    # Experiences CRUD (tambahkan kalau ada)
    experiences_list_create,
    experience_detail,

    # Public APIs
    public_talents_list,
    public_talent_detail,

    # ViewSets
    ProfileViewSet,
    SkillViewSet,
    ExperienceViewSet,

    # ✅ CV DOWNLOAD - CUMA 1 INI AJA!
    download_public_cv_pdf,

    # 🔥 ADMIN LOGIN
    admin_login,
    admin_list_students,
    admin_toggle_student_status
)


# ============================================
# ROUTER (ViewSets)
# ============================================
router = DefaultRouter()
router.register(r'profiles', ProfileViewSet, basename='profile')
router.register(r'skills', SkillViewSet, basename='skill')
router.register(r'experiences', ExperienceViewSet, basename='experience')


# ============================================
# URL PATTERNS
# ============================================
urlpatterns = [
    # ============================================
    # AUTHENTICATION
    # ============================================
    path('auth/register/', JWTRegisterView.as_view(), name='jwt-register'),
    path('auth/login/', JWTLoginView.as_view(), name='jwt-login'),

    # ========================================
    # 🔥 ADMIN LOGIN (NEW!)
    # ========================================
    path('admin/login/', admin_login, name='admin-login'),

    # ========================================
    # 👥 ADMIN - MANAGE STUDENTS API (NEW!)
    # ========================================
    path('admin/students/', admin_list_students, name='admin-students'),
    path('admin/students/<int:profile_id>/toggle/',
         admin_toggle_student_status, name='admin-toggle-status'),
         

    # ============================================
    # DASHBOARD (Authenticated)
    # ============================================
    path('dashboard/', DashboardView.as_view(), name='dashboard'),

    # ============================================
    # PROFILE MANAGEMENT (Authenticated)
    # ============================================
    path('profile/', profile_view, name='profile'),
    path('profile/photo/delete/', delete_profile_photo,
         name='delete-profile-photo'),

    # ============================================
    # SKILLS CRUD (Authenticated)
    # ============================================
    path('skills/', skills_list_create, name='skills-list-create'),
    path('skills/<int:skill_id>/', skill_detail, name='skill-detail'),

    # ============================================
    # EXPERIENCES CRUD (Authenticated)
    # ============================================
    path('experiences/', experiences_list_create,
         name='experiences-list-create'),
    path('experiences/<int:experience_id>/',
         experience_detail, name='experience-detail'),

    # ============================================
    # PUBLIC API (No Authentication Required)
    # ============================================
    path('public/list/', public_talents_list, name='public-talents-list'),
    path('public/detail/<int:pk>/', public_talent_detail,
         name='public-talent-detail'),

    # ============================================
    # ✅ CV DOWNLOAD - PUBLIC ACCESS (TANPA LOGIN)
    # ============================================
    path('cv/download/<int:talent_id>/',
         download_public_cv_pdf, name='download-public-cv'),

    # ============================================
    # ROUTER (ViewSets)
    # ============================================
    path('', include(router.urls)),
]
