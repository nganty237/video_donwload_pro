"""
Accounts - Serializers (couche data MVT)
Conversion Model <-> JSON
"""
from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    a_cle_gemini = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'avatar', 'is_premium', 'a_cle_gemini', 'created_at']
        read_only_fields = ['id', 'email', 'is_premium', 'created_at']

    def get_a_cle_gemini(self, obj):
        return bool(obj.get_gemini_api_key())
