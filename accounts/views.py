"""
Accounts - Vues (View/Controller MVT)
Profil utilisateur + authentification + RGPD
"""
import logging
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import User, AuditLog
from .serializers import UserSerializer

from videodl.utils import _log_audit, _get_ip


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profil(request):
    """GET /api/me/ - Retourne le profil de l'utilisateur connecte."""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def historique(request):
    """GET /api/me/history/ - Historique des telechargements."""
    from downloader.models import DownloadHistory
    historique_qs = DownloadHistory.objects.filter(
        user=request.user
    ).select_related('video')[:50]
    data = [
        {
            'id': h.id,
            'video_title': h.video.title if h.video else 'Inconnu',
            'video_url': h.video.url if h.video else '',
            'status': h.status,
            'created_at': h.created_at.isoformat(),
        }
        for h in historique_qs
    ]
    return Response(data)


# --- RGPD : Droit a l'oubli (Art. 17) ---

@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def supprimer_compte(request):
    """DELETE /api/me/delete/ - Droit a l'oubli RGPD Art. 17.
    Supprime TOUTES les donnees de l'utilisateur.
    """
    user = request.user
    ip = _get_ip(request)
    _log_audit(user, 'delete_account', ip)

    # Supprimer les donnees liees
    from downloader.models import Video, DownloadHistory
    from ai.models import Transcription, Summary, QAExchange, QuizResult
    from quotas.models import UserQuota, AdReward

    Video.objects.filter(user=user).delete()
    DownloadHistory.objects.filter(user=user).delete()
    QAExchange.objects.filter(user=user).delete()
    QuizResult.objects.filter(user=user).delete()
    AdReward.objects.filter(user=user).delete()
    UserQuota.objects.filter(user=user).delete()

    # Anonymiser l'utilisateur plutot que supprimer (garder trace audit)
    user.email = f'deleted_{user.id}@anonymous.com'
    user.username = f'deleted_{user.id}'
    user.avatar = ''
    user.google_id = ''
    user.is_active = False
    user.save()

    return Response({'message': 'Compte et donnees supprimes conformement au RGPD.'},
                    status=status.HTTP_200_OK)


# --- RGPD : Portabilite des donnees (Art. 20) ---

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def exporter_donnees(request):
    """GET /api/me/export/ - Export toutes les donnees de l'utilisateur (RGPD Art. 20)."""
    from downloader.models import Video, DownloadHistory
    from ai.models import Transcription, Summary, QAExchange, QuizResult
    from quotas.models import UserQuota, AdReward
    import json

    user = request.user
    ip = _get_ip(request)
    _log_audit(user, 'export_data', ip)

    donnees = {
        'profil': {
            'email': user.email,
            'username': user.username,
            'date_inscription': user.created_at.isoformat(),
        },
        'telechargements': [
            {'url': v.url, 'titre': v.title, 'statut': v.status, 'date': v.created_at.isoformat()}
            for v in Video.objects.filter(user=user)
        ],
        'transcriptions': [
            {'texte': t.text[:500], 'source': t.source, 'date': t.created_at.isoformat()}
            for t in Transcription.objects.filter(video__user=user)
        ],
        'resumes': [
            {'texte': s.text[:500], 'date': s.created_at.isoformat()}
            for s in Summary.objects.filter(video__user=user)
        ],
        'questions_reponses': [
            {'question': q.question, 'reponse': q.answer[:500], 'date': q.created_at.isoformat()}
            for q in QAExchange.objects.filter(user=user)
        ],
        'quiz': [
            {'score': q.score, 'total': q.total, 'date': q.created_at.isoformat()}
            for q in QuizResult.objects.filter(user=user)
        ],
    }

    return Response(donnees, status=status.HTTP_200_OK)


# --- RGPD : Consentement cookies (Art. 6) ---

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def consentement_cookies(request):
    """POST /api/me/cookie-consent/ - Enregistre le consentement cookies RGPD."""
    user = request.user
    user.consentement_cookies = True
    user.consentement_date = timezone.now()
    user.save()

    ip = _get_ip(request)
    _log_audit(user, 'cookie_consent', ip, 'Consentement cookies accepte')

    return Response({'message': 'Consentement cookies enregistre.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_gemini_key(request):
    """POST /api/accounts/me/gemini-key/ - Enregistre la cle API Gemini de l'utilisateur."""
    api_key = request.data.get('gemini_api_key', '')
    request.user.set_gemini_api_key(api_key)
    request.user.save()
    return Response({'message': 'Clé API Gemini personnelle enregistrée et chiffrée avec succès !'})
