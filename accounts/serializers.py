"""
Accounts - Serializers (couche data MVT)
Conversion Model <-> JSON
"""
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'avatar', 'is_premium', 'created_at']
        read_only_fields = ['id', 'email', 'is_premium', 'created_at']
