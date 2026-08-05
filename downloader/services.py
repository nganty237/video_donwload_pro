"""
Downloader - Services (logique metier MVT)
Validation URL, detection plateforme, logique yt-dlp
"""
import re
import os
import yt_dlp
from django.conf import settings


def valider_url(url: str) -> bool:
    """Valide qu'une URL est autorisee (anti-injection)."""
    patterns = getattr(settings, 'ALLOWED_URL_PATTERNS', [])
    return any(re.match(pattern, url) for pattern in patterns)


def detecter_plateforme(url: str) -> str:
    """Detecte la plateforme a partir de l'URL."""
    if re.match(r'^https?://(www\.)?(youtube\.com|youtu\.be)/', url):
        return 'youtube'
    elif re.match(r'^https?://(www\.)?linkedin\.com/', url):
        return 'linkedin'
    elif re.match(r'^https?://(www\.)?instagram\.com/', url):
        return 'instagram'
    return 'autre'


def telecharger_video(url: str, quality: str, media_type: str, output_dir: str) -> dict:
    """Logique de telechargement via yt-dlp.
    Retourne dict avec title, file_path (relatif a MEDIA_ROOT), erreur.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Format selon le type
    if media_type == 'audio':
        format_spec = 'bestaudio/best'
        outtmpl = os.path.join(output_dir, '%(title).50s.%(ext)s')
        postprocessors = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
    else:
        # Si qualite = "best", pas de filtre height
        q = quality.replace('p', '')
        if q == 'best' or not q.isdigit():
            format_spec = 'bestvideo+bestaudio/best'
        else:
            format_spec = f'bestvideo[height<={q}]+bestaudio/best[height<={q}]/best'
        outtmpl = os.path.join(output_dir, '%(title).50s.%(ext)s')
        postprocessors = [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }]

    ydl_opts = {
        'format': format_spec,
        'outtmpl': outtmpl,
        'postprocessors': postprocessors,
        'quiet': True,
        'no_warnings': True,
        'ffmpeg_location': os.path.join(settings.BASE_DIR, 'ffmpeg_bin'),
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'Video sans titre')
            # Trouver le fichier telecharge
            filename = ydl.prepare_filename(info)
            if media_type == 'audio':
                filename = filename.rsplit('.', 1)[0] + '.mp3'
            elif filename.endswith('.webm'):
                filename = filename.rsplit('.', 1)[0] + '.mp4'

            # Stocker un chemin relatif a MEDIA_ROOT pour portabilite s'il se trouve dans MEDIA_ROOT
            media_root_str = str(settings.MEDIA_ROOT)
            norm_filename = os.path.normpath(filename)
            norm_media_root = os.path.normpath(media_root_str)
            if norm_filename.startswith(norm_media_root):
                rel_filename = os.path.relpath(norm_filename, norm_media_root)
            else:
                rel_filename = filename

            return {
                'title': title,
                'file_path': rel_filename,
                'erreur': None,
            }

    except Exception as e:
        return {
            'title': '',
            'file_path': '',
            'erreur': str(e),
        }

