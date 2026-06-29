"""Downloader - Admin"""
from django.contrib import admin
from .models import Video, DownloadHistory

admin.site.register(Video)
admin.site.register(DownloadHistory)
