"""
Accounts - Adapter personnalisé pour allauth social login.
Connecte un user existant (même email) au lieu de créer un doublon.
"""
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter


class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def pre_social_login(self, request, sociallogin):
        # Si le compte social est déjà lié à un user existant, ne rien faire
        if sociallogin.is_existing:
            return
        # Si un user avec le même email existe déjà, le connecter
        email = sociallogin.user.email
        if email:
            from accounts.models import User
            try:
                user = User.objects.get(email=email)
                sociallogin.connect(request, user)
            except User.DoesNotExist:
                pass
