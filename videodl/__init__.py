"""videodl - __init__.py (charge Celery au demarrage)"""
from .celery import app as celery_app

__all__ = ('celery_app',)
