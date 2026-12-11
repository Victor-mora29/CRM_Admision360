"""
URLs para la API REST (RF-G15)
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import PersonaViewSet, PostulacionViewSet

router = DefaultRouter()
router.register(r'personas', PersonaViewSet)
router.register(r'postulaciones', PostulacionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]