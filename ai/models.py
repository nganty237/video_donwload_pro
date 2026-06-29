"""
AI - Modeles (Model MVT)
Transcription, Resume, Q&A, Quiz
"""
from django.db import models
from django.conf import settings


class Transcription(models.Model):
    """Transcription d'une video."""
    video = models.OneToOneField('downloader.Video', on_delete=models.CASCADE)
    text = models.TextField()
    source = models.CharField(max_length=20, default='gemini')  # subtitles, gemini
    langue = models.CharField(max_length=10, default="auto")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Transcription de {self.video}"


class Summary(models.Model):
    """Resume genere par IA."""
    video = models.OneToOneField('downloader.Video', on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resume de {self.video}"


class QAExchange(models.Model):
    """Echange question-reponse sur une video."""
    video = models.ForeignKey('downloader.Video', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    question = models.TextField()
    answer = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Q&A: {self.question[:50]}..."


class QuizResult(models.Model):
    """Resultat d'un quiz sur une video."""
    video = models.ForeignKey('downloader.Video', on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz_json = models.TextField()  # JSON string du quiz complet
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Quiz: {self.score}/{self.total} - {self.video}"
