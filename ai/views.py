"""
AI - Vues (View/Controller MVT)
Endpoints transcription, resume, Q&A, quiz
"""
import json
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import Transcription, Summary, QAExchange, QuizResult
from .serializers import (
    TranscriptionRequestSerializer, SummaryRequestSerializer,
    QARequestSerializer, QuizRequestSerializer, QuizValidateSerializer,
)
from .services import transcrire_video, generer_resume, repondre_question, generer_quiz
from quotas.services import verifier_quota, consommer_quota
from downloader.models import Video


import uuid
from downloader.services import valider_url, detecter_plateforme


def _obtenir_video(user, data):
    """Obtient une instance Video a partir de video_id ou url.
    Retourne (video, message_erreur, status_code).
    """
    video_id = data.get('video_id')
    url = data.get('url')

    if video_id:
        try:
            return Video.objects.get(id=video_id, user=user), None, status.HTTP_200_OK
        except Video.DoesNotExist:
            return None, 'Video non trouvee.', status.HTTP_404_NOT_FOUND
    elif url:
        if not valider_url(url):
            return None, 'URL non autorisee. Plateformes supportees : YouTube, LinkedIn, Instagram.', status.HTTP_400_BAD_REQUEST
        video = Video.objects.filter(user=user, url=url).first()
        if not video:
            video = Video.objects.create(
                user=user,
                url=url,
                platform=detecter_plateforme(url),
                file_token=uuid.uuid4()
            )
        return video, None, status.HTTP_200_OK
    return None, 'Veuillez indiquer un ID de video ou une URL.', status.HTTP_400_BAD_REQUEST


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def transcrire(request):
    """POST /api/transcribe/ - Transcrit une video."""
    serializer = TranscriptionRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    video, err, err_status = _obtenir_video(request.user, serializer.validated_data)
    if err:
        return Response({'erreur': err}, status=err_status)

    langue = serializer.validated_data.get('langue', 'auto')

    # Verifier quota
    ok, message = verifier_quota(request.user, 'transcriptions')
    if not ok:
        return Response({'erreur': message}, status=status.HTTP_403_FORBIDDEN)

    # Lancer tache asynchrone
    from .tasks import transcrire_video_task
    task = transcrire_video_task.delay(video.id, langue)

    return Response({
        'task_id': task.id,
        'video_id': video.id,
        'status': 'processing',
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resumer(request):
    """POST /api/summarize/ - Genere un resume d'une video."""
    serializer = SummaryRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    video, err, err_status = _obtenir_video(request.user, serializer.validated_data)
    if err:
        return Response({'erreur': err}, status=err_status)

    ok, message = verifier_quota(request.user, 'summaries')
    if not ok:
        return Response({'erreur': message}, status=status.HTTP_403_FORBIDDEN)

    # Lance tache asynchrone
    from .tasks import resumer_video_task
    task = resumer_video_task.delay(video.id)

    return Response({
        'task_id': task.id,
        'video_id': video.id,
        'status': 'processing',
    }, status=status.HTTP_202_ACCEPTED)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def question_reponse(request):
    """POST /api/qa/ - Repond a une question sur une video."""
    serializer = QARequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    video, err, err_status = _obtenir_video(request.user, serializer.validated_data)
    if err:
        return Response({'erreur': err}, status=err_status)

    question = serializer.validated_data['question']

    ok, message = verifier_quota(request.user, 'qa')
    if not ok:
        return Response({'erreur': message}, status=status.HTTP_403_FORBIDDEN)

    reponse, erreur = repondre_question(video, question)

    if erreur:
        return Response({'erreur': erreur}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    qa = QAExchange.objects.create(
        video=video,
        user=request.user,
        question=question,
        answer=reponse,
    )
    consommer_quota(request.user, 'qa')

    return Response({
        'question': question,
        'answer': reponse,
        'id': qa.id,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generer_quiz_view(request):
    """POST /api/quiz/generate/ - Genere un quiz QCM."""
    serializer = QuizRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    video, err, err_status = _obtenir_video(request.user, serializer.validated_data)
    if err:
        return Response({'erreur': err}, status=err_status)


    ok, message = verifier_quota(request.user, 'quizzes')
    if not ok:
        return Response({'erreur': message}, status=status.HTTP_403_FORBIDDEN)

    quiz_data, erreur = generer_quiz(video)

    if erreur:
        return Response({'erreur': erreur}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    quiz = QuizResult.objects.create(
        video=video,
        user=request.user,
        quiz_json=json.dumps(quiz_data),
        total=len(quiz_data),
    )
    consommer_quota(request.user, 'quizzes')

    return Response({
        'quiz_id': quiz.id,
        'questions': quiz_data,
    })



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def valider_quiz(request):
    """POST /api/quiz/validate/ - Valide les reponses d'un quiz."""
    serializer = QuizValidateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    quiz_id = serializer.validated_data['quiz_result_id']
    reponses = serializer.validated_data['reponses']

    try:
        quiz = QuizResult.objects.get(id=quiz_id, user=request.user)
    except QuizResult.DoesNotExist:
        return Response({'erreur': 'Quiz non trouve.'}, status=status.HTTP_404_NOT_FOUND)

    quiz_data = json.loads(quiz.quiz_json)
    score = 0
    resultats = []

    for i, q in enumerate(quiz_data):
        reponse_correcte = q.get('reponse', 0)
        reponse_user = reponses[i] if i < len(reponses) else -1

        if reponse_user == reponse_correcte:
            score += 1

        resultats.append({
            'question': q.get('question', ''),
            'reponse_user': reponse_user,
            'reponse_correcte': reponse_correcte,
            'correct': reponse_user == reponse_correcte,
            'explication': q.get('explication', ''),
        })

    quiz.score = score
    quiz.save()

    return Response({
        'score': score,
        'total': len(quiz_data),
        'resultats': resultats,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resultat_transcription(request, video_id):
    """GET /api/transcribe/<video_id>/result/ - Recupere le resultat."""
    try:
        transcription = Transcription.objects.get(video_id=video_id)
        if transcription.text and transcription.text.startswith("Erreur"):
            return Response({'erreur': transcription.text})
        return Response({
            'text': transcription.text,
            'source': transcription.source,
            'langue': transcription.langue,
        })
    except Transcription.DoesNotExist:
        try:
            video = Video.objects.get(id=video_id, user=request.user)
            return Response({'status': video.status}, status=status.HTTP_202_ACCEPTED)
        except Video.DoesNotExist:
            return Response({'erreur': 'Non trouve.'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def resultat_resume(request, video_id):
    """GET /api/ai/summarize/<video_id>/result/ - Recupere le resume."""
    try:
        summary = Summary.objects.get(video_id=video_id)
        if summary.text and summary.text.startswith("Erreur"):
            return Response({'erreur': summary.text})
        return Response({
            'text': summary.text,
        })
    except Summary.DoesNotExist:
        try:
            video = Video.objects.get(id=video_id, user=request.user)
            return Response({'status': video.status}, status=status.HTTP_202_ACCEPTED)
        except Video.DoesNotExist:
            return Response({'erreur': 'Non trouve.'}, status=status.HTTP_404_NOT_FOUND)
