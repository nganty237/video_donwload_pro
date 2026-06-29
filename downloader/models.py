"""
Downlader - Modeles (Model MVT)
Video + historique des telechargements
"""
from django.db import models
from django.conf import settings


class Video(models.Model):
    """Video telechargee ou en cours de telechargement."""
    PLATFORMS = [
        ('youtube', 'YouTube'),
        ('linkedin', 'LinkedIn'),
        ('instagram', 'Instagram'),
        ('autre', 'Autre'),
    ]
    MEDIA_TYPES = [
        ('video', 'Video'),
        ('audio', 'Audio'),
    ]
    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('downloading', 'En cours'),
        ('completed', 'Termine'),
        ('failed', 'Echoue'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    url = models.URLField(max_length=2000)
    title = models.CharField(max_length=500, blank=True)
    platform = models.CharField(max_length=50, choices=PLATFORMS, default='youtube')
    file_path = models.CharField(max_length=1000, blank=True)
    file_token = models.UUIDField(null=True, blank=True, unique=True)  # Token non devinable (OWASP A01)
    quality = models.CharField(max_length=100, blank=True)
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPES, default='video')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title or self.url} ({self.status})"


class DownloadHistory(models.Model):
    """Historique des telechargements."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=20, default='success')
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'download histories'

    def __str__(self):
        return f"{self.user.email} - {self.video} - {self.status}"
