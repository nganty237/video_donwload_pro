"""Quotas - Admin"""
from django.contrib import admin
from .models import UserQuota, AdReward

admin.site.register(UserQuota)
admin.site.register(AdReward)
