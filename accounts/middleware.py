from django.contrib.auth import logout
from django.shortcuts import redirect
from django.utils.cache import patch_cache_control


class AccountSecurityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        was_authenticated = request.user.is_authenticated or '_auth_user_id' in request.session
        if request.user.is_authenticated:
            if request.session.get('account_version') != request.user.session_version:
                logout(request)
                response = redirect('login')
                patch_cache_control(response, no_store=True, private=True)
                return response
            if request.user.must_change_password and request.path not in ('/password/', '/logout/'):
                response = redirect('password-change')
                patch_cache_control(response, no_store=True, private=True)
                return response
        elif '_auth_user_id' in request.session:
            logout(request)
        response = self.get_response(request)
        if was_authenticated or request.path in ('/login/', '/password/'):
            patch_cache_control(response, no_store=True, private=True)
        return response
