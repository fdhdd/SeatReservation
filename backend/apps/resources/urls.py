from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import StudyRoomViewSet, SeatViewSet

router = DefaultRouter()
router.register(r'rooms', StudyRoomViewSet, basename='room')
router.register(r'seats', SeatViewSet, basename='seat')

urlpatterns = [
    path('', include(router.urls)),
]