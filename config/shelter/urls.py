from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import *

router = DefaultRouter()
router.register(r'animals', AnimalViewSet)
router.register(r'enclosures', EnclosureViewSet)
router.register(r'volunteers', VolunteerViewSet)
router.register(r'walks', WalkViewSet)
router.register(r'auditlogs', AuditLogViewSet)
router.register(r'stats', StatsViewSet, basename='stats')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', RegisterView.as_view(), name='register'),
]