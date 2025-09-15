from rest_framework.permissions import BasePermission
from .models import Administrator
class MyPermission(BasePermission):
    def has_permission(self, request, view):
        return isinstance(request.user, Administrator)
