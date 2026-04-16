from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AvailableSeatAPIView, ReservationRulesAPIView, ReservationViewSet


router = DefaultRouter()
router.register(r'', ReservationViewSet, basename='reservation')

urlpatterns = [
    path('rules/', ReservationRulesAPIView.as_view(), name='reservation-rules'),
    path('available-seats/', AvailableSeatAPIView.as_view(), name='reservation-available-seats'),
    path('', include(router.urls)),
]
