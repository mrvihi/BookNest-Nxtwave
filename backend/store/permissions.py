from rest_framework.permissions import BasePermission, SAFE_METHODS
class IsSeller(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.user_type == "seller")
