import logging
from accounts.models import AuditLog

audit_logger = logging.getLogger('audit')

def _log_audit(user, action, ip, details=''):
    """Enregistre une action dans le journal d'audit."""
    AuditLog.objects.create(
        user=user,
        action=action,
        ip_address=ip,
        details=details,
    )
    audit_logger.info(
        action,
        extra={'user': user.email if user else 'anon', 'ip': ip}
    )

def _get_ip(request):
    """Recupere l'IP reelle du client (derriere proxy si besoin)."""
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '0.0.0.0')
