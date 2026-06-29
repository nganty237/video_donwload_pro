"""Quotas - URLs"""
from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'quotas'

urlpatterns = [
    path('', views.mes_quotas, name='mes_quotas'),
    path('reward-ad/', views.recompense_pub, name='recompense_pub'),

    # Pages (Templates MVT)
    path('page/', TemplateView.as_view(template_name='quotas/quotas.html'), name='page-quotas'),
]
