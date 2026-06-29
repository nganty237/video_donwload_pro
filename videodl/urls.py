"""videodl - URLs principales"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth Google OAuth (django-allauth)
    path('accounts/', include('allauth.urls')),

    # API endpoints
    path('api/accounts/', include('accounts.urls')),
    path('api/download/', include('downloader.urls')),
    path('api/ai/', include('ai.urls')),
    path('api/quotas/', include('quotas.urls')),

    # Pages (Templates MVT)
    path('', TemplateView.as_view(template_name='home.html'), name='home'),
]
