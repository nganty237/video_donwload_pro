"""
Accounts - Signals (creation automatique du quota a l'inscription)
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from quotas.models import UserQuota


from django.contrib.auth.signals import user_login_failed, user_logged_in
from videodl.middleware import BruteForceProtectionMiddleware
from videodl.utils import _get_ip


@receiver(post_save, sender=get_user_model())
def creer_quota_utilisateur(sender, instance, created, **kwargs):
    """Cree automatiquement les quotas quand un utilisateur est inscrit."""
    if created:
        UserQuota.objects.get_or_create(user=instance)


@receiver(user_login_failed)
def enregistrer_echec_connexion(sender, credentials, request=None, **kwargs):
    """Enregistre un echec de connexion pour la protection brute-force."""
    if request:
        ip = _get_ip(request)
        BruteForceProtectionMiddleware.register_failed_attempt(ip)


@receiver(user_logged_in)
def reinitialiser_tentatives_connexion(sender, request=None, user=None, **kwargs):
    """Reinitialise le compteur d'echecs apres connexion reussie."""
    if request:
        ip = _get_ip(request)
        BruteForceProtectionMiddleware.reset_attempts(ip)

