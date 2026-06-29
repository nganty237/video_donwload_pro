"""videodl - Configuration Celery"""
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'videodl.settings')

app = Celery('videodl')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
