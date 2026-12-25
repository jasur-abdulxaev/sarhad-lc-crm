from ipaddress import ip_address

from django.contrib.auth import logout
from django.conf import settings
from django.shortcuts import redirect
from django.utils.cache import patch_cache_control


class TrustedProxyMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        proto = request.META.pop('HTTP_X_FORWARDED_PROTO', '')
        client = request.META.pop('HTTP_X_FORWARDED_FOR', '')
        if request.META.get('REMOTE_ADDR') in settings.TRUSTED_PROXY_IPS:
            if proto in ('http', 'https'):
                request.META['HTTP_X_FORWARDED_PROTO'] = proto
            try:
                request.META['REMOTE_ADDR'] = str(ip_address(client))
            except ValueError:
                pass
        return self.get_response(request)


class AccountSecurityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        was_authenticated = request.user.is_authenticated or '_auth_user_id' in request.session
        if request.user.is_authenticated:
            needs_owner_factor = (settings.OWNER_MFA_REQUIRED and request.user.role == 'SUPERADMIN'
                and request.session.get('owner_mfa') is not True)
            if request.session.get('account_version') != request.user.session_version or needs_owner_factor:
                in_app = request.session.get('app_teacher')
                logout(request)
                response = redirect('portal:home' if in_app else 'login')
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
