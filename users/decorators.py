from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from functools import wraps


def manager_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')

        if hasattr(request.user, 'profile') and request.user.profile.is_manager():
            return view_func(request, *args, **kwargs)

        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)

        raise PermissionDenied("Доступ разрешен только менеджерам")

    return _wrapped_view


def customer_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')

        if hasattr(request.user, 'profile') and request.user.profile.is_customer():
            return view_func(request, *args, **kwargs)

        raise PermissionDenied("Доступ разрешен только покупателям")

    return _wrapped_view


def admin_or_manager_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('users:login')

        if hasattr(request.user, 'profile'):
            if request.user.profile.is_admin() or request.user.profile.is_manager():
                return view_func(request, *args, **kwargs)

        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)

        raise PermissionDenied("Доступ разрешен только администраторам и менеджерам")

    return _wrapped_view