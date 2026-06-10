from rest_framework import permissions


class IsCustomerUser(permissions.BasePermission):
    """Allows access only to authenticated customer profiles."""

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and hasattr(request.user, "profile")
            and request.user.profile.type == "customer"
        )


class IsBusinessOwner(permissions.BasePermission):
    """Allows order updates only for the assigned business user."""

    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, "profile")
            and request.user.profile.type == "business"
        )

    def has_object_permission(self, request, view, obj):
        return obj.business_user == request.user


class IsAdminUser(permissions.BasePermission):
    """Allows access only to Django staff users."""

    def has_permission(self, request, view):
        return request.user and request.user.is_staff
