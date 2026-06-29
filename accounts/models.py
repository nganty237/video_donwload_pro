"""
Accounts - Modele utilisateur personnalise (Model MVT)
Auth Google OAuth + profil utilisateur + chiffrement email
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from cryptography.fernet import Fernet
from django.conf import settings
import base64, hashlib


def _get_fernet():
    """Retourne une instance Fernet pour le chiffrement des champs sensibles."""
    key = settings.FIELD_ENCRYPTION_KEY
    if not key:
        # Fallback : derive depuis SECRET_KEY (dev only)
        key = base64.urlsafe_b64encode(
            hashlib.sha256(settings.SECRET_KEY.encode()).digest()
        )
    return Fernet(key)


class User(AbstractUser):
    """Utilisateur personnalise avec support Google OAuth."""
    email = models.EmailField(unique=True)
    avatar = models.URLField(blank=True)
    google_id = models.CharField(max_length=255, null=True, unique=True, blank=True)
    is_premium = models.BooleanField(default=False)
    premium_expires = models.DateTimeField(null=True, blank=True)
    consentement_cookies = models.BooleanField(default=False)
    consentement_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email

    @property
    def has_premium(self):
        """Verifie si l'utilisateur a un abonnement premium actif."""
        from django.utils import timezone
        if not self.is_premium:
            return False
        if self.premium_expires and self.premium_expires < timezone.now():
            self.is_premium = False
            self.save()
            return False
        return True

    @property
    def google_id_decrypte(self):
        """Dechiffre le google_id si necessaire."""
        if not self.google_id:
            return ''
        try:
            return _get_fernet().decrypt(self.google_id.encode()).decode()
        except Exception:
            return self.google_id


class AuditLog(models.Model):
    """Journal d'audit des actions sensibles (OWASP A09)."""
    ACTIONS = [
        ('login', 'Connexion'),
        ('login_failed', 'Tentative connexion echouee'),
        ('logout', 'Deconnexion'),
        ('download', 'Telechargement'),
        ('transcription', 'Transcription'),
        ('delete_account', 'Suppression compte'),
        ('export_data', 'Export donnees'),
        ('cookie_consent', 'Consentement cookies'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=50, choices=ACTIONS)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    details = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} - {self.user or 'Anonyme'} - {self.created_at}"
