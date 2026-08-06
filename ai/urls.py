"""AI - URLs"""
from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'ai'

urlpatterns = [
    path('transcribe/', views.transcrire, name='transcrire'),
    path('transcribe/<int:video_id>/result/', views.resultat_transcription, name='resultat-transcription'),
    path('summarize/', views.resumer, name='resumer'),
    path('summarize/<int:video_id>/result/', views.resultat_resume, name='resultat-resume'),
    path('qa/', views.question_reponse, name='qa'),
    path('quiz/generate/', views.generer_quiz_view, name='generer-quiz'),
    path('quiz/validate/', views.valider_quiz, name='valider-quiz'),

    # Pages (Templates MVT)
    path('page/transcrire/', TemplateView.as_view(template_name='ai/transcrire.html'), name='page-transcrire'),
    path('page/resumer/', TemplateView.as_view(template_name='ai/resumer.html'), name='page-resumer'),
    path('page/qa/', TemplateView.as_view(template_name='ai/qa.html'), name='page-qa'),
    path('page/quiz/', TemplateView.as_view(template_name='ai/quiz.html'), name='page-quiz'),
]
