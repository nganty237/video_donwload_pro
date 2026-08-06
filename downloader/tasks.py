"""
Downloader - Taches Celery (taches asynchrones)
Telechargement video en arriere-plan
"""
from celery import shared_task
from django.conf import settings
import os
from .models import Video, DownloadHistory
from .services import telecharger_video


@shared_task(bind=True)
def telecharger_video_task(self, video_id):
    """Tache Celery pour telecharger une video."""
    try:
        video = Video.objects.get(id=video_id)
        video.status = 'downloading'
        video.save()

        output_dir = os.path.join(settings.MEDIA_ROOT, 'downloads', str(video.user_id))
        resultat = telecharger_video(
            url=video.url,
            quality=video.quality,
            media_type=video.media_type,
            output_dir=output_dir,
        )

        if resultat['erreur']:
            video.status = 'failed'
            video.error_message = resultat['erreur']
            video.save()
            DownloadHistory.objects.create(
                user=video.user,
                video=video,
                status='failed',
                error_message=resultat['erreur'],
            )
        else:
            video.status = 'completed'
            video.title = resultat['title']
            video.file_path = resultat['file_path']
            video.save()
            DownloadHistory.objects.create(
                user=video.user,
                video=video,
                status='success',
            )
            from quotas.services import consommer_quota
            consommer_quota(video.user, 'downloads')


    except Video.DoesNotExist:
        pass
    except Exception as e:
        try:
            video = Video.objects.get(id=video_id)
            video.status = 'failed'
            video.error_message = str(e)
            video.save()
        except Video.DoesNotExist:
            pass
