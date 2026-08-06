"""
Downloader - Serializers (couche data MVT)
"""
from rest_framework import serializers
from .models import Video, DownloadHistory


class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ['id', 'url', 'title', 'platform', 'quality', 'media_type', 'status', 'file_token', 'created_at']
        read_only_fields = ['id', 'title', 'platform', 'status', 'file_token', 'created_at']


class DownloadRequestSerializer(serializers.Serializer):
    url = serializers.URLField(max_length=2000)
    quality = serializers.CharField(default='720p')
    media_type = serializers.ChoiceField(choices=['video', 'audio'], default='video')
