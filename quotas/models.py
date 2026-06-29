"""
Quotas - Modeles (Model MVT)
Gestion des quotas quotidiens et recompenses pub
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class UserQuota(models.Model):
    """Quotas quotidiens par utilisateur."""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    downloads_remaining = models.IntegerField(default=3)
    transcriptions_remaining = models.IntegerField(default=2)
    summaries_remaining = models.IntegerField(default=1)
    quizzes_remaining = models.IntegerField(default=1)
    qa_remaining = models.IntegerField(default=5)
    last_reset = models.DateField(auto_now_add=True)

    def reset_if_needed(self):
        """Reinitialise les quotas si c'est un nouveau jour."""
        today = timezone.now().date()
        if self.last_reset < today:
            from django.conf import settings as ds
            defaults = ds.DEFAULT_QUOTAS
            self.downloads_remaining = defaults['downloads']
            self.transcriptions_remaining = defaults['transcriptions']
            self.summaries_remaining = defaults['summaries']
            self.quizzes_remaining = defaults['quizzes']
            self.qa_remaining = defaults['qa']
            self.last_reset = today
            self.save()

    def __str__(self):
        return f"Quota de {self.user.email}"


class AdReward(models.Model):
    """Historique des recompenses apres visionnage pub."""
    REWARD_TYPES = [
        ('video_reward', 'Pub video reward'),
        ('banner_click', 'Clic banniere'),
        ('push_notification', 'Notification push'),
    ]
    FEATURE_CHOICES = [
        ('downloads', 'Telechargement'),
        ('transcriptions', 'Transcription'),
        ('summaries', 'Resume'),
        ('quizzes', 'Quiz'),
        ('qa', 'Q&A'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    feature = models.CharField(max_length=50, choices=FEATURE_CHOICES)
    reward_type = models.CharField(max_length=50, choices=REWARD_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.feature} ({self.reward_type})"
