"""
Downloader - Vues (View/Controller MVT)
Endpoints telechargement video
"""
import re
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import Video, DownloadHistory
from .serializers import VideoSerializer, DownloadRequestSerializer
from .services import valider_url, detecter_plateforme
from quotas.services import verifier_quota, consommer_quota


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def lancer_telechargement(request):
    """POST /api/download/ - Lance un telechargement video."""
    import uuid
    from videodl.utils import _log_audit, _get_ip

    serializer = DownloadRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    url = serializer.validated_data['url']
    quality = serializer.validated_data['quality']
    media_type = serializer.validated_data['media_type']

    # Validation URL (securite OWASP A03)
    if not valider_url(url):
        return Response(
            {'erreur': 'URL non autorisee. Plateformes supportees : YouTube, LinkedIn, Instagram.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # Verifier quota
    ok, message = verifier_quota(request.user, 'downloads')
    if not ok:
        return Response({'erreur': message}, status=status.HTTP_403_FORBIDDEN)

    # Creer la video en BDD avec token non devinable
    video = Video.objects.create(
        user=request.user,
        url=url,
        quality=quality,
        media_type=media_type,
        platform=detecter_plateforme(url),
        file_token=uuid.uuid4(),
    )

    # Lancer la tache Celery asynchrone
    from .tasks import telecharger_video_task
    task = telecharger_video_task.delay(video.id)

    # Audit log
    _log_audit(request.user, 'download', _get_ip(request), f'URL: {url}')


    return Response({
        'task_id': task.id,
        'video_id': video.id,
        'file_token': str(video.file_token),
        'status': 'pending',
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def statut_telechargement(request, video_id):
    """GET /api/download/<video_id>/status/ - Statut du telechargement."""
    try:
        video = Video.objects.get(id=video_id, user=request.user)
    except Video.DoesNotExist:
        return Response({'erreur': 'Video non trouvee.'}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        'video_id': video.id,
        'title': video.title,
        'status': video.status,
        'file_token': str(video.file_token) if video.file_token else None,
        'error_message': video.error_message,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def fichier_telecharge(request, file_token):
    """GET /api/download/<file_token>/file/ - Retourne le fichier via token non devinable (OWASP A01)."""
    try:
        video = Video.objects.get(file_token=file_token, user=request.user)
    except (Video.DoesNotExist, ValueError):
        return Response({'erreur': 'Fichier non trouve.'}, status=status.HTTP_404_NOT_FOUND)

    if video.status != 'completed' or not video.file_path:
        return Response({'erreur': 'Fichier non disponible.'}, status=status.HTTP_404_NOT_FOUND)

    from django.http import FileResponse
    import os
    chemin = os.path.join(settings.MEDIA_ROOT, video.file_path)
    dossier = os.path.dirname(chemin)

    if not os.path.exists(chemin) and os.path.exists(dossier):
        fichiers = [f for f in os.listdir(dossier) if not f.endswith('.part')]
        if fichiers:
            chemin = os.path.join(dossier, fichiers[0])

    if not os.path.exists(chemin):
        return Response({'erreur': 'Fichier introuvable sur le serveur.'}, status=status.HTTP_404_NOT_FOUND)

    nom_fichier = os.path.basename(chemin)
    return FileResponse(open(chemin, 'rb'), as_attachment=True, filename=nom_fichier)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liste_telechargements(request):
    """GET /api/download/ - Liste des telechargements de l'utilisateur."""
    videos = Video.objects.filter(user=request.user)[:20]
    serializer = VideoSerializer(videos, many=True)
    return Response(serializer.data)
