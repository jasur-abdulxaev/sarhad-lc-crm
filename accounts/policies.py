from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404

from .models import User


def is_management(user):
    return user.is_authenticated and user.is_active and user.role in (
        User.Role.SUPERADMIN, User.Role.ADMIN,
    )


def management_required(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not is_management(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


def require_assignment(user, assigned_teacher_id):
    """Object guard; academics must additionally check effective dates/status."""
    if is_management(user):
        return
    if not user.is_authenticated or not user.is_active:
        raise PermissionDenied
    if user.role != User.Role.TEACHER or user.pk != assigned_teacher_id:
        raise Http404
