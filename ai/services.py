"""
AI - Services (logique metier MVT)
Appels Gemini API, transcription, resume, Q&A, quiz
"""
import os
import json
import yt_dlp
from django.conf import settings
from google import genai
from .models import Transcription


def _get_gemini_client(user=None):
    """Retourne un client Gemini configure avec la cle API personnelle utilisateur ou serveur."""
    api_key = ''
    if user and hasattr(user, 'get_gemini_api_key'):
        api_key = user.get_gemini_api_key()
    if not api_key:
        api_key = getattr(settings, 'GEMINI_API_KEY', '')

    if not api_key:
        raise ValueError("Clé API Gemini non configurée. Ajoutez votre clé API Gemini personnelle (gratuite sur aistudio.google.com) dans votre profil.")
    return genai.Client(api_key=api_key)


def extraire_sous_titres_youtube(url: str, langue: str = "auto") -> str | None:
    """Extrait les sous-titres YouTube directement depuis l'API ou VTT. Retourne le texte ou None."""
    import urllib.request
    try:
        ydl_opts = {'quiet': True, 'no_warnings': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        subtitles = info.get('subtitles', {}) or {}
        auto_caps = info.get('automatic_captions', {}) or {}

        # Ordre des langues a chercher
        target_langs = [langue] if langue != 'auto' else ['fr', 'en', 'en-orig']
        
        # Chercher d'abord dans subtitles officiels, puis auto_caps
        caption_tracks = None
        for lang in target_langs:
            if lang in subtitles:
                caption_tracks = subtitles[lang]
                break
            if lang in auto_caps:
                caption_tracks = auto_caps[lang]
                break

        if not caption_tracks and auto_caps:
            # Prendre le premier dispo si aucune langue cible n'est trouvee
            first_key = list(auto_caps.keys())[0]
            caption_tracks = auto_caps[first_key]

        if caption_tracks:
            # Chercher format json3 en priorite
            json3_urls = [c['url'] for c in caption_tracks if c.get('ext') == 'json3']
            if json3_urls:
                req = urllib.request.urlopen(json3_urls[0])
                data = json.loads(req.read().decode('utf-8'))
                segs = [seg['utf8'] for event in data.get('events', []) for seg in event.get('segs', []) if 'utf8' in seg]
                text = ' '.join(segs).strip()
                if text:
                    return text
    except Exception:
        pass

    # Fallback VTT temporaire
    dossier_temp = os.path.join(settings.MEDIA_ROOT, 'temp_subs')
    os.makedirs(dossier_temp, exist_ok=True)
    subtitleslangs = ["fr", "en"] if langue == "auto" else [langue]
    ydl_opts = {
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": subtitleslangs,
        "subtitlesformat": "vtt",
        "outtmpl": os.path.join(dossier_temp, "%(id)s"),
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        info = yt_dlp.YoutubeDL({"quiet": True}).extract_info(url, download=False)
        video_id = info.get("id", "unknown")
        for code in subtitleslangs:
            vtt_path = os.path.join(dossier_temp, f"{video_id}.{code}.vtt")
            if os.path.exists(vtt_path):
                return _parse_vtt(vtt_path)
    except Exception:
        pass
    return None


def _parse_vtt(chemin: str) -> str:
    """Parse un fichier VTT et retourne le texte propre."""
    lignes = []
    with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
        for ligne in f:
            ligne = ligne.strip()
            if not ligne or ligne.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
                continue
            if "-->" in ligne:
                continue
            if ligne.startswith(("<", "[")):
                continue
            lignes.append(ligne)

    texte = " ".join(lignes)
    import re
    texte = re.sub(r'<[^>]+>', '', texte)
    return texte.strip()


def _formater_erreur_gemini(e: Exception) -> str:
    """Formate les erreurs d'API Gemini en messages utilisateur clairs."""
    msg = str(e)
    if '429' in msg or 'RESOURCE_EXHAUSTED' in msg or 'Quota exceeded' in msg:
        return "L'API Gemini de Google est temporairement saturée (Limite de requêtes par minute atteinte). Veuillez attendre 1 à 2 minutes avant de réessayer."
    if 'API_KEY' in msg or 'API key' in msg:
        return "Clé API Gemini non configurée ou invalide. Ajoutez une clé GEMINI_API_KEY au fichier .env."
    return f"Erreur IA : {msg}"


def transcrire_avec_gemini(chemin_video: str, langue: str = "auto", user=None) -> tuple[str | None, str]:
    """Transcrit une video via Gemini API. Retourne (transcription, erreur)."""
    if not chemin_video or not os.path.exists(chemin_video):
        return None, "Le fichier video local n'existe pas pour l'analyse Gemini. Ajoutez GEMINI_API_KEY au .env pour le cloud."

    try:
        client = _get_gemini_client(user)
    except ValueError as e:
        return None, _formater_erreur_gemini(e)

    try:
        fichier_upload = client.files.upload(file=chemin_video)

        import time
        while fichier_upload.state == "PROCESSING":
            time.sleep(2)
            fichier_upload = client.files.get(name=fichier_upload.name)

        if fichier_upload.state == "FAILED":
            return None, "Echec du traitement du fichier par Gemini."

        _langues = {"auto": "la langue originale de l'audio", "fr": "francais", "en": "anglais"}
        _langue_cible = _langues.get(langue, _langues["auto"])

        reponse = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[
                f"Transcris integralement le contenu audio de ce fichier en {_langue_cible}. "
                "Organise le texte en paragraphes aeres (un paragraphe tous les 4-5 phrases). "
                "Retourne uniquement le texte transcrit, sans commentaires ni formatage supplementaire.",
                fichier_upload,
            ],
        )

        if reponse.text:
            return reponse.text.strip(), ""
        return None, "Aucune transcription generee."

    except Exception as e:
        return None, _formater_erreur_gemini(e)


def transcrire_video(url: str, chemin_video: str, langue: str = "auto", user=None) -> tuple[str, str]:
    """Tente de transcrire : 1) Sous-titres 2) Gemini fallback."""
    sous_titres = extraire_sous_titres_youtube(url, langue)
    if sous_titres and sous_titres.strip():
        return sous_titres.strip(), "sous-titres"

    if chemin_video:
        transcript, erreur = transcrire_avec_gemini(chemin_video, langue, user)
        if transcript:
            return transcript.strip(), "gemini"
        return "", erreur or "Impossible de transcrire cette video."

    return "", "Aucun sous-titre disponible sur la video. Pour transcrire l'audio sans sous-titres, ajoutez une clé GEMINI_API_KEY dans le fichier .env."


def generer_resume(video, langue: str = "auto") -> tuple[str, str]:
    """Genere un resume de la video via Gemini."""
    try:
        client = _get_gemini_client(video.user)
    except ValueError as e:
        return "", _formater_erreur_gemini(e)

    try:
        transcription = Transcription.objects.filter(video=video).first()
        if transcription and transcription.text and not transcription.text.startswith("Erreur"):
            sous_titres = transcription.text
        else:
            chemin_video = video.file_path if video.file_path else ""
            sous_titres, _ = transcrire_video(video.url, chemin_video, langue, video.user)
        
        if not sous_titres:
            return "", "Impossible d'extraire le contenu de la video pour le resume."

        _langues = {"auto": "la langue du contenu", "fr": "francais", "en": "anglais"}
        _langue_cible = _langues.get(langue, _langues["auto"])

        reponse = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[
                f"Fais un resume detaille en {_langue_cible} du contenu suivant. "
                "Structure le resume avec des points cles et des sections si necessaire. "
                f"\n\nContenu:\n{sous_titres}"
            ],
        )

        if reponse.text:
            return reponse.text.strip(), ""
        return "", "Aucun resume genere."

    except Exception as e:
        return "", _formater_erreur_gemini(e)


def repondre_question(video, question: str) -> tuple[str, str]:
    """Repond a une question sur une video via Gemini."""
    try:
        client = _get_gemini_client(video.user)
    except ValueError as e:
        return "", _formater_erreur_gemini(e)

    try:
        transcription = Transcription.objects.filter(video=video).first()
        if transcription and transcription.text and not transcription.text.startswith("Erreur"):
            sous_titres = transcription.text
        else:
            chemin_video = video.file_path if video.file_path else ""
            sous_titres, _ = transcrire_video(video.url, chemin_video, "auto", video.user)
            
        if not sous_titres:
            return "", "Impossible d'extraire le contenu de la video."

        reponse = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[
                f"""Tu es un assistant qui repond aux questions sur le contenu d'une video.
Reponds dans la meme langue que la question de l'utilisateur (anglais si la question est en anglais, francais si elle est en francais, etc.).
Si possible, indique a quel moment de la video l'information est mentionnee.

Contenu de la video:
{sous_titres}

Question: {question}""",
            ],
        )

        if reponse.text:
            return reponse.text.strip(), ""
        return "", "Aucune reponse generee."

    except Exception as e:
        return "", _formater_erreur_gemini(e)


def generer_quiz(video, nb_questions: int = 5) -> tuple[list, str]:
    """Genere un quiz QCM sur la video via Gemini."""
    try:
        client = _get_gemini_client(video.user)
    except ValueError as e:
        return [], _formater_erreur_gemini(e)

    try:
        transcription = Transcription.objects.filter(video=video).first()
        if transcription and transcription.text and not transcription.text.startswith("Erreur"):
            sous_titres = transcription.text
        else:
            chemin_video = video.file_path if video.file_path else ""
            sous_titres, _ = transcrire_video(video.url, chemin_video, "auto", video.user)
            
        if not sous_titres:
            return [], "Impossible d'extraire le contenu de la video."

        reponse = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=[
                f"""Genere un quiz de {nb_questions} questions a choix multiples base sur cette video.
Pour chaque question, donne exactement 4 options et indique la bonne reponse.
Format JSON obligatoire (pas de markdown, pas de backticks):

[
  {{
    "question": "...",
    "options": ["A) ...", "B) ...", "C) ...", "D) ..."],
    "reponse": 0,
    "explication": "..."
  }}
]

Le champ "reponse" est l'index (0-3) de la bonne option.

Contenu de la video:
{sous_titres}"""
            ],
        )

        if not reponse.text:
            return [], "Aucun quiz genere."

        texte = reponse.text.strip()
        if texte.startswith("```"):
            texte = texte.split("```")[1]
            if texte.startswith(("json", "JSON")):
                texte = texte[4:]

        quiz = json.loads(texte)
        return quiz, ""

    except json.JSONDecodeError:
        return [], "Erreur de format dans la reponse de l'IA."
    except Exception as e:
        return [], _formater_erreur_gemini(e)
