"""Accounts - URLs"""
from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'accounts'

urlpatterns = [
    path('me/', views.profil, name='profil'),
    path('me/history/', views.historique, name='historique'),
    path('me/delete/', views.supprimer_compte, name='supprimer-compte'),
    path('me/export/', views.exporter_donnees, name='exporter-donnees'),
    path('me/cookie-consent/', views.consentement_cookies, name='consentement-cookies'),
    path('me/gemini-key/', views.update_gemini_key, name='update-gemini-key'),
    
    # Template Views
    path('profil/', TemplateView.as_view(template_name='accounts/profil.html'), name='page-profil'),
    path('rgpd/', TemplateView.as_view(template_name='accounts/rgpd.html'), name='page-rgpd'),
    path('conditions/', TemplateView.as_view(template_name='accounts/conditions.html'), name='page-conditions'),
    path('exporter/', TemplateView.as_view(template_name='accounts/exporter.html'), name='page-exporter'),
    path('historique/', TemplateView.as_view(template_name='accounts/historique.html'), name='page-historique'),
]
