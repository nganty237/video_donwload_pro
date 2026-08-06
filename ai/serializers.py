"""
AI - Serializers (couche data MVT)
"""
from rest_framework import serializers
from .models import Transcription, Summary, QAExchange, QuizResult


class BaseAIRequestSerializer(serializers.Serializer):
    video_id = serializers.IntegerField(required=False, allow_null=True)
    url = serializers.URLField(max_length=2000, required=False, allow_blank=True)


    def validate(self, data):
        if not data.get('video_id') and not data.get('url'):
            raise serializers.ValidationError("Veuillez fournir un video_id ou une URL de video.")
        return data


class TranscriptionRequestSerializer(BaseAIRequestSerializer):
    langue = serializers.ChoiceField(choices=['auto', 'fr', 'en'], default='auto')


class SummaryRequestSerializer(BaseAIRequestSerializer):
    pass


class QARequestSerializer(BaseAIRequestSerializer):
    question = serializers.CharField(max_length=2000)


class QuizRequestSerializer(BaseAIRequestSerializer):
    pass



class QuizValidateSerializer(serializers.Serializer):
    quiz_result_id = serializers.IntegerField()
    reponses = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=True,
    )


class TranscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transcription
        fields = ['id', 'text', 'source', 'langue', 'created_at']


class SummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Summary
        fields = ['id', 'text', 'created_at']


class QAExchangeSerializer(serializers.ModelSerializer):
    class Meta:
        model = QAExchange
        fields = ['id', 'question', 'answer', 'created_at']


class QuizResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizResult
        fields = ['id', 'quiz_json', 'score', 'total', 'created_at']
