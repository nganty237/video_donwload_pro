"""
Accounts - Signals (creation automatique du quota a l'inscription)
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from quotas.models import UserQuota


@receiver(post_save, sender=get_user_model())
def creer_quota_utilisateur(sender, instance, created, **kwargs):
    """Cree automatiquement les quotas quand un utilisateur est inscrit."""
    if created:
        UserQuota.objects.get_or_create(user=instance)
