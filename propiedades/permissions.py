"""Permiso: solo el dueño (o un admin) puede editar/eliminar su propiedad (RNF-03)."""
from rest_framework import permissions


class EsPropietarioOSoloLectura(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.propietario == request.user or request.user.is_staff
