"""
AI - Taches Celery asynchrones
"""
from celery import shared_task
from .models import Transcription, Summary
from downloader.models import Video
from .services import transcrire_video, generer_resume


@shared_task
def transcrire_video_task(video_id, langue="auto"):
    """Tache Celery pour transcrire une video."""
    try:
        video = Video.objects.get(id=video_id)
        chemin = video.file_path if video.file_path else None

        if not chemin:
            # Pas de fichier local, utiliser URL uniquement (sous-titres)
            texte, source = transcrire_video(video.url, "", langue)
        else:
            texte, source = transcrire_video(video.url, chemin, langue)

        if texte:
            Transcription.objects.update_or_create(
                video=video,
                defaults={'text': texte, 'source': source, 'langue': langue}
            )
    except Video.DoesNotExist:
        pass
    except Exception as e:
        Transcription.objects.update_or_create(
            video_id=video_id,
            defaults={'text': '', 'source': 'erreur', 'langue': langue}
        )


@shared_task
def resumer_video_task(video_id):
    """Tache Celery pour generer un resume."""
    try:
        video = Video.objects.get(id=video_id)
        texte, erreur = generer_resume(video)

        if texte:
            Summary.objects.update_or_create(
                video=video,
                defaults={'text': texte}
            )
        else:
            Summary.objects.update_or_create(
                video=video,
                defaults={'text': f"Erreur: {erreur}"}
            )
    except Video.DoesNotExist:
        pass
    except Exception as e:
        Summary.objects.update_or_create(
            video_id=video_id,
            defaults={'text': f"Erreur: {str(e)}"}
        )
