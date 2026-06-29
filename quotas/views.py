"""
Quotas - Vues (View/Controller MVT)
Endpoints quotas et recompenses pub
"""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import UserQuota, AdReward
from .services import get_or_create_quota, ajouter_credit_pub, quota_dict


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_quotas(request):
    """GET /api/quotas/ - Retourne les quotas restants."""
    quota = get_or_create_quota(request.user)
    return Response(quota_dict(quota))


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def recompense_pub(request):
    """POST /api/quotas/reward-ad/ - Accorde +1 credit apres pub video reward."""
    feature = request.data.get('feature')
    features_valides = ['downloads', 'transcriptions', 'summaries', 'quizzes', 'qa']

    if feature not in features_valides:
        return Response(
            {'erreur': f'Feature invalide. Valides : {features_valides}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    reward_type = request.data.get('reward_type', 'video_reward')
    quotas = ajouter_credit_pub(request.user, feature, reward_type)

    return Response({
        'message': f'+1 credit pour {feature} !',
        'quotas': quotas,
    }, status=status.HTTP_200_OK)
