from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock
from .models import Transcription, Summary, QAExchange, QuizResult
from downloader.models import Video
from quotas.models import UserQuota

User = get_user_model()


class AIServicesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
        self.video = Video.objects.create(
            user=self.user,
            url='https://youtube.com/watch?v=test',
            title='Test Video'
        )

    @patch('ai.services.yt_dlp.YoutubeDL')
    def test_extraire_sous_titres_youtube_none(self, mock_ytdl):
        # Simuler yt_dlp echouant a trouver des sous-titres
        mock_ytdl_instance = MagicMock()
        mock_ytdl.return_value.__enter__.return_value = mock_ytdl_instance
        mock_ytdl_instance.download.return_value = None
        
        from ai.services import extraire_sous_titres_youtube
        result = extraire_sous_titres_youtube(self.video.url, "fr")
        
        # On s'attend a None car les fichiers n'existent pas
        self.assertIsNone(result)

    @patch('ai.services._get_gemini_client')
    def test_repondre_question_success(self, mock_get_client):
        # Configuration du mock Gemini
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.models.generate_content.return_value.text = "Voici la reponse a votre question."
        
        # Simuler une transcription preexistante
        Transcription.objects.create(
            video=self.video,
            text="Ceci est le texte de la video.",
            source="test"
        )
        
        from ai.services import repondre_question
        reponse, erreur = repondre_question(self.video, "Quelle est la question ?")
        
        self.assertEqual(erreur, "")
        self.assertEqual(reponse, "Voici la reponse a votre question.")

    @patch('ai.services._get_gemini_client')
    def test_generer_quiz_success(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        # Simuler un retour JSON de Gemini
        json_response = '''[
            {
                "question": "Question 1?",
                "options": ["A", "B", "C", "D"],
                "reponse": 0,
                "explication": "Explication 1"
            }
        ]'''
        mock_client.models.generate_content.return_value.text = json_response
        
        Transcription.objects.create(video=self.video, text="Texte.")
        
        from ai.services import generer_quiz
        quiz, erreur = generer_quiz(self.video, nb_questions=1)
        
        self.assertEqual(erreur, "")
        self.assertEqual(len(quiz), 1)
        self.assertEqual(quiz[0]['question'], "Question 1?")


class AIViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
        UserQuota.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)
        self.video = Video.objects.create(
            user=self.user,
            url='https://youtube.com/watch?v=test'
        )

    @patch('ai.tasks.transcrire_video_task.delay')
    def test_transcrire_view_success(self, mock_delay):
        mock_delay.return_value.id = 'task-id-123'
        
        response = self.client.post('/api/ai/transcribe/', {
            'video_id': self.video.id,
            'langue': 'fr'
        })
        
        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.data['status'], 'processing')
        mock_delay.assert_called_once_with(self.video.id, 'fr')

    def test_transcrire_view_invalid_video(self):
        response = self.client.post('/api/ai/transcribe/', {
            'video_id': 9999,  # Video inexistante
            'langue': 'fr'
        })
        
        self.assertEqual(response.status_code, 404)

    @patch('ai.views.repondre_question')
    def test_question_reponse_view(self, mock_repondre):
        mock_repondre.return_value = ("Reponse test", "")
        
        response = self.client.post('/api/ai/qa/', {
            'video_id': self.video.id,
            'question': 'Test question ?'
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['answer'], "Reponse test")
        
        # Verifier la creation en base
        self.assertEqual(QAExchange.objects.count(), 1)
        qa = QAExchange.objects.first()
        self.assertEqual(qa.question, 'Test question ?')

    @patch('ai.views.generer_quiz')
    def test_generer_quiz_view(self, mock_generer):
        mock_quiz_data = [{"question": "Q1", "reponse": 1}]
        mock_generer.return_value = (mock_quiz_data, "")
        
        response = self.client.post('/api/ai/quiz/generate/', {
            'video_id': self.video.id
        })
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(QuizResult.objects.count(), 1)
        self.assertEqual(response.data['questions'], mock_quiz_data)
