from rest_framework import permissions


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Allow full access only to admins. 
    Read-only for others.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Allow access only to object owners or admins.
    """

    def has_object_permission(self, request, view, obj):
        if request.user and request.user.is_staff:
            return True
        return obj.user == request.user


class IsSelfOrAdmin(permissions.BasePermission):
    """
    Users can access/update their own profile only.
    Admins can access anyone.
    """

    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.id == request.user.id


class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_staff


class IsOwnerOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user


class IsOrderEditable(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if obj.status in ["shipped", "delivered", "cancelled"]:
            return request.method in permissions.SAFE_METHODS
        return True


class IsReviewAuthor(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.user == request.user or request.user.is_staff
