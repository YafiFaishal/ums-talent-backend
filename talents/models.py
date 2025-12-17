from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    """Model profil mahasiswa - One-to-One dengan User"""
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile')
    nama = models.CharField(max_length=200)
    nim = models.CharField(max_length=50, unique=True, blank=True, null=True)
    prodi = models.CharField(max_length=100)
    angkatan = models.CharField(max_length=10)
    bio = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='foto/', blank=True, null=True)

    # Contact Information
    kontak_email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)  # ✅ NEW!
    instagram = models.CharField(max_length=100, blank=True, null=True)
    linkedin = models.CharField(max_length=200, blank=True, null=True)
    github = models.CharField(max_length=200, blank=True, null=True)  # ✅ NEW!

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nama} - {self.prodi}"

    class Meta:
        ordering = ['-created_at']


class Skill(models.Model):
    """Model skill mahasiswa"""
    LEVEL_CHOICES = [
        ('Pemula', 'Pemula'),
        ('Menengah', 'Menengah'),
        ('Mahir', 'Mahir'),
    ]

    profile = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name='skills')
    nama_skill = models.CharField(max_length=100)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nama_skill} - {self.level}"

    class Meta:
        unique_together = ['profile', 'nama_skill']
        ordering = ['-created_at']


class Experience(models.Model):
    """Model pengalaman mahasiswa"""
    profile = models.ForeignKey(
        Profile, on_delete=models.CASCADE, related_name='experiences')
    judul = models.CharField(max_length=200)
    deskripsi = models.TextField()
    tahun = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.judul} - {self.profile.nama}"

    class Meta:
        ordering = ['-tahun', '-created_at']


class CVDownloadLog(models.Model):
    """Model untuk tracking CV downloads"""
    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='download_logs'
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.CharField(max_length=500, blank=True)
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-downloaded_at']
        verbose_name = 'CV Download Log'
        verbose_name_plural = 'CV Download Logs'

    def __str__(self):
        return f"{self.profile.nama} - {self.downloaded_at}"

