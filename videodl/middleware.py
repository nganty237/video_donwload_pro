"""
Middleware de securite (OWASP + RGPD)
- Protection brute force (OWASP A07)
- Audit logging automatique
- Headers securite supplementaires
"""
import time
from django.http import JsonResponse
from django.conf import settings


class BruteForceProtectionMiddleware:
    """Protection contre les attaques brute force (OWASP A07).
    Limite les tentatives de connexion par IP.
    5 tentatives max par IP en 5 minutes.
    """
    ATTEMPTS_LIMIT = 5
    WINDOW_SECONDS = 300  # 5 minutes
    LOCKOUT_SECONDS = 600  # 10 minutes de blocage

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        return response

    def process_view(self, request, view_func, view_args, view_kwargs):
        """Verifie les tentatives avant d'executer la vue de login."""
        from django.contrib.auth import authenticate

        # Ne s'applique qu'aux tentatives de login
        if not request.path.startswith('/accounts/') or request.method != 'POST':
            return None

        ip = self._get_ip(request)
        cache_key = f'bf_{ip}'

        # Utiliser le cache Django pour stocker les tentatives
        from django.core.cache import cache
        attempts = cache.get(cache_key, {'count': 0, 'locked_until': 0})

        # Verifier si bloque
        now = time.time()
        if attempts.get('locked_until', 0) > now:
            return JsonResponse(
                {'erreur': f'Compte temporairement bloque. Reessayez dans {int((attempts["locked_until"] - now) / 60)} minutes.'},
                status=429,
            )

        return None

    @staticmethod
    def _get_ip(request):
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded:
            return x_forwarded.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '0.0.0.0')

    @staticmethod
    def register_failed_attempt(ip):
        """Enregistre une tentative echouee."""
        from django.core.cache import cache
        cache_key = f'bf_{ip}'
        attempts = cache.get(cache_key, {'count': 0, 'locked_until': 0})
        attempts['count'] += 1

        if attempts['count'] >= BruteForceProtectionMiddleware.ATTEMPTS_LIMIT:
            attempts['locked_until'] = time.time() + BruteForceProtectionMiddleware.LOCKOUT_SECONDS

        cache.set(cache_key, attempts, BruteForceProtectionMiddleware.WINDOW_SECONDS)

    @staticmethod
    def reset_attempts(ip):
        """Reinitialise les tentatives apres connexion reussie."""
        from django.core.cache import cache
        cache.delete(f'bf_{ip}')


class SecurityHeadersMiddleware:
    """Ajoute des headers de securite supplementaires (OWASP A05)."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # Protection contre le MIME sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        # Protection contre le clickjacking
        response['X-Frame-Options'] = 'DENY'
        # Referrer policy (RGPD - ne pas fuir les URLs)
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        # Permissions policy (desactiver les features GPS, camera, micro)
        response['Permissions-Policy'] = 'geolocation=(), camera=(), microphone=()'

        # Content-Security-Policy header
        csp_parts = []
        if hasattr(settings, 'CSP_DEFAULT_SRC'):
            csp_parts.append(f"default-src {' '.join(settings.CSP_DEFAULT_SRC)}")
        if hasattr(settings, 'CSP_SCRIPT_SRC'):
            csp_parts.append(f"script-src {' '.join(settings.CSP_SCRIPT_SRC)}")
        if hasattr(settings, 'CSP_STYLE_SRC'):
            csp_parts.append(f"style-src {' '.join(settings.CSP_STYLE_SRC)}")
        if hasattr(settings, 'CSP_FONT_SRC'):
            csp_parts.append(f"font-src {' '.join(settings.CSP_FONT_SRC)}")
        if hasattr(settings, 'CSP_IMG_SRC'):
            csp_parts.append(f"img-src {' '.join(settings.CSP_IMG_SRC)}")
        if hasattr(settings, 'CSP_CONNECT_SRC'):
            csp_parts.append(f"connect-src {' '.join(settings.CSP_CONNECT_SRC)}")
        if hasattr(settings, 'CSP_FRAME_SRC'):
            csp_parts.append(f"frame-src {' '.join(settings.CSP_FRAME_SRC)}")
        if csp_parts:
            response['Content-Security-Policy'] = "; ".join(csp_parts)

        return response

