"""Downloader - URLs"""
from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'downloader'

urlpatterns = [
    path('', views.lancer_telechargement, name='lancer'),
    path('<int:video_id>/status/', views.statut_telechargement, name='statut'),
    path('<uuid:file_token>/file/', views.fichier_telecharge, name='fichier'),
    path('list/', views.liste_telechargements, name='liste'),

    # Pages (Templates MVT)
    path('page/', TemplateView.as_view(template_name='downloader/lancer.html'), name='page-lancer'),
    path('page/list/', TemplateView.as_view(template_name='downloader/liste.html'), name='page-liste'),
]
