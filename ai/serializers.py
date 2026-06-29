"""
AI - Serializers (couche data MVT)
"""
from rest_framework import serializers
from .models import Transcription, Summary, QAExchange, QuizResult


class TranscriptionRequestSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()
    langue = serializers.ChoiceField(choices=['auto', 'fr', 'en'], default='auto')


class SummaryRequestSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()


class QARequestSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()
    question = serializers.CharField(max_length=2000)


class QuizRequestSerializer(serializers.Serializer):
    video_id = serializers.IntegerField()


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
