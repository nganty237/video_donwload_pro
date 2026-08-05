"""
Quotas - Services (logique metier MVT)
Verification et consommation des quotas
"""
from .models import UserQuota, AdReward


def get_or_create_quota(user):
    """Recupere ou cree le quota d'un utilisateur."""
    quota, created = UserQuota.objects.get_or_create(user=user)
    if not created:
        quota.reset_if_needed()
    return quota


def verifier_quota(user, feature: str) -> tuple[bool, str]:
    """Verifie si l'utilisateur a encore des credits pour une fonctionnalite.
    Retourne (ok, message).
    """
    if user.has_premium:
        return True, ""

    quota = get_or_create_quota(user)
    mapping = {
        'downloads': quota.downloads_remaining,
        'transcriptions': quota.transcriptions_remaining,
        'summaries': quota.summaries_remaining,
        'quizzes': quota.quizzes_remaining,
        'qa': quota.qa_remaining,
    }

    restant = mapping.get(feature, 0)
    if restant > 0:
        return True, f"Il vous reste {restant} credit(s)."
    return False, f"Quota atteint pour {feature}. Regardez une pub pour obtenir un credit supplementaire."


def consommer_quota(user, feature: str, quantite: int = 1):
    """Consomme un credit de quota."""
    if user.has_premium:
        return

    quota = get_or_create_quota(user)
    mapping = {
        'downloads': 'downloads_remaining',
        'transcriptions': 'transcriptions_remaining',
        'summaries': 'summaries_remaining',
        'quizzes': 'quizzes_remaining',
        'qa': 'qa_remaining',
    }

    champ = mapping.get(feature)
    if champ:
        valeur_actuelle = getattr(quota, champ)
        setattr(quota, champ, max(0, valeur_actuelle - quantite))
        quota.save()


def ajouter_credit_pub(user, feature: str, reward_type: str = 'video_reward') -> dict:
    """Ajoute un credit apres visionnage d'une pub.
    Ne depasse jamais le plafond de 3 credits.
    """
    quota = get_or_create_quota(user)
    mapping = {
        'downloads': 'downloads_remaining',
        'transcriptions': 'transcriptions_remaining',
        'summaries': 'summaries_remaining',
        'quizzes': 'quizzes_remaining',
        'qa': 'qa_remaining',
    }

    MAX_CREDITS = 3
    champ = mapping.get(feature)
    ajoute = False
    message = ""

    if champ:
        valeur_actuelle = getattr(quota, champ)
        if valeur_actuelle >= MAX_CREDITS:
            message = f"Vous possédez déjà le maximum de {MAX_CREDITS} crédits. Utilisez vos crédits actuels avant d'en obtenir d'autres."
        else:
            nouvelle_valeur = min(MAX_CREDITS, valeur_actuelle + 1)
            setattr(quota, champ, nouvelle_valeur)
            quota.save()
            ajoute = True
            message = f"+1 crédit ajouté ! Vous avez maintenant {nouvelle_valeur}/{MAX_CREDITS} crédits."

            AdReward.objects.create(
                user=user,
                feature=feature,
                reward_type=reward_type,
            )

    return {
        'message': message,
        'ajoute': ajoute,
        'quotas': quota_dict(quota)
    }


def quota_dict(quota) -> dict:
    """Convertit un quota en dictionnaire."""
    return {
        'downloads': quota.downloads_remaining,
        'transcriptions': quota.transcriptions_remaining,
        'summaries': quota.summaries_remaining,
        'quizzes': quota.quizzes_remaining,
        'qa': quota.qa_remaining,
        'is_premium': quota.user.has_premium,
    }
