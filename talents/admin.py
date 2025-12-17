from .models import Profile, Skill, Experience, CVDownloadLog
from django.contrib import admin
from .models import Profile, Skill, Experience


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('nama', 'prodi', 'angkatan', 'is_active', 'created_at')
    list_filter = ('prodi', 'angkatan', 'is_active')
    search_fields = ('nama', 'prodi', 'kontak_email')
    list_editable = ('is_active',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('nama_skill', 'level', 'profile', 'created_at')
    list_filter = ('level',)
    search_fields = ('nama_skill', 'profile__nama')


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('judul', 'profile', 'tahun', 'created_at')
    list_filter = ('tahun',)
    search_fields = ('judul', 'profile__nama')


@admin.register(CVDownloadLog)
class CVDownloadLogAdmin(admin.ModelAdmin):
    list_display = ['profile', 'ip_address', 'downloaded_at']
    list_filter = ['downloaded_at']
    search_fields = ['profile__nama', 'ip_address']
    readonly_fields = ['profile', 'ip_address', 'user_agent', 'downloaded_at']

    def has_add_permission(self, request):
        return False  # Disable manual adding
    

    
