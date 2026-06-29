"""AI - Admin"""
from django.contrib import admin
from .models import Transcription, Summary, QAExchange, QuizResult

admin.site.register(Transcription)
admin.site.register(Summary)
admin.site.register(QAExchange)
admin.site.register(QuizResult)
