from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from unittest.mock import patch, MagicMock
from .models import Video, DownloadHistory
from .services import valider_url, detecter_plateforme, telecharger_video
from quotas.models import UserQuota

User = get_user_model()


class DownloaderServicesTests(TestCase):
    def test_valider_url(self):
        self.assertTrue(valider_url('https://www.youtube.com/watch?v=12345'))
        self.assertTrue(valider_url('https://youtu.be/12345'))
        self.assertTrue(valider_url('https://www.linkedin.com/posts/xyz'))
        self.assertTrue(valider_url('https://www.instagram.com/p/abc'))
        self.assertFalse(valider_url('https://www.malicious-site.com/video'))

    def test_detecter_plateforme(self):
        self.assertEqual(detecter_plateforme('https://www.youtube.com/watch?v=12345'), 'youtube')
        self.assertEqual(detecter_plateforme('https://youtu.be/12345'), 'youtube')
        self.assertEqual(detecter_plateforme('https://www.linkedin.com/posts/xyz'), 'linkedin')
        self.assertEqual(detecter_plateforme('https://www.instagram.com/p/abc'), 'instagram')
        self.assertEqual(detecter_plateforme('https://www.vimeo.com/123'), 'autre')

    @patch('downloader.services.yt_dlp.YoutubeDL')
    def test_telecharger_video_success(self, mock_ytdl_class):
        # Configuration du mock
        mock_ytdl = MagicMock()
        mock_ytdl_class.return_value.__enter__.return_value = mock_ytdl
        mock_ytdl.extract_info.return_value = {'title': 'Ma video test', 'ext': 'mp4'}
        mock_ytdl.prepare_filename.return_value = '/tmp/ma_video_test.mp4'

        result = telecharger_video('https://youtube.com/watch?v=test', '720p', 'video', '/tmp')

        self.assertIsNone(result['erreur'])
        self.assertEqual(result['title'], 'Ma video test')
        self.assertEqual(result['file_path'], '/tmp/ma_video_test.mp4')
        mock_ytdl.extract_info.assert_called_once()

    @patch('downloader.services.yt_dlp.YoutubeDL')
    def test_telecharger_video_error(self, mock_ytdl_class):
        # Configuration du mock pour simuler une erreur
        mock_ytdl = MagicMock()
        mock_ytdl_class.return_value.__enter__.return_value = mock_ytdl
        mock_ytdl.extract_info.side_effect = Exception("Erreur de telechargement")

        result = telecharger_video('https://youtube.com/watch?v=test', '720p', 'video', '/tmp')

        self.assertIsNotNone(result['erreur'])
        self.assertEqual(result['erreur'], 'Erreur de telechargement')


class DownloaderTasksTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
        self.video = Video.objects.create(
            user=self.user,
            url='https://youtube.com/watch?v=test',
            quality='720p',
            media_type='video',
        )

    @patch('downloader.tasks.telecharger_video')
    def test_telecharger_video_task_success(self, mock_telecharger):
        # Mock de la fonction de service
        mock_telecharger.return_value = {
            'title': 'Test Titre',
            'file_path': '/path/to/file.mp4',
            'erreur': None
        }

        # Import local pour eviter les problemes d'importation circulaire
        from downloader.tasks import telecharger_video_task
        telecharger_video_task(self.video.id)

        # Verification de la mise a jour du modele
        self.video.refresh_from_db()
        self.assertEqual(self.video.status, 'completed')
        self.assertEqual(self.video.title, 'Test Titre')
        
        # Verification de l'historique
        history_count = DownloadHistory.objects.filter(video=self.video, status='success').count()
        self.assertEqual(history_count, 1)

    @patch('downloader.tasks.telecharger_video')
    def test_telecharger_video_task_failure(self, mock_telecharger):
        # Mock de la fonction de service pour echec
        mock_telecharger.return_value = {
            'title': '',
            'file_path': '',
            'erreur': 'Video indisponible'
        }

        from downloader.tasks import telecharger_video_task
        telecharger_video_task(self.video.id)

        self.video.refresh_from_db()
        self.assertEqual(self.video.status, 'failed')
        self.assertEqual(self.video.error_message, 'Video indisponible')
        
        history_count = DownloadHistory.objects.filter(video=self.video, status='failed').count()
        self.assertEqual(history_count, 1)


class DownloaderViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
        UserQuota.objects.get_or_create(user=self.user)
        self.client.force_login(self.user)

    @patch('downloader.tasks.telecharger_video_task.delay')
    def test_lancer_telechargement_view(self, mock_delay):
        mock_delay.return_value.id = 'task-id-123'

        response = self.client.post('/api/download/', {
            'url': 'https://www.youtube.com/watch?v=123',
            'quality': '720p',
            'media_type': 'video'
        })

        self.assertEqual(response.status_code, 202)
        self.assertEqual(response.data['status'], 'pending')
        self.assertEqual(response.data['task_id'], 'task-id-123')
        
        # Verification que la video est creee en base
        self.assertEqual(Video.objects.count(), 1)
        video = Video.objects.first()
        mock_delay.assert_called_once_with(video.id)

    def test_lancer_telechargement_invalid_url(self):
        response = self.client.post('/api/download/', {
            'url': 'https://www.invalid-url.com/video',
            'quality': '720p',
            'media_type': 'video'
        })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Video.objects.count(), 0)

    def test_statut_telechargement_view(self):
        video = Video.objects.create(
            user=self.user,
            url='https://youtube.com/watch?v=test',
            status='downloading',
            title='Test video'
        )

        response = self.client.get(f'/api/download/{video.id}/status/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'downloading')
        self.assertEqual(response.data['title'], 'Test video')
