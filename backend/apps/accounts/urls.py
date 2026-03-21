from django.urls import path

from .views import LoginAPIView, MeAPIView, LogoutAPIView, RefreshTokenAPIView, MenuAPIView, PermissionsAPIView

urlpatterns = [
    path('login/', LoginAPIView.as_view(), name='auth-login'),
    path('logout/', LogoutAPIView.as_view(), name='auth-logout'),
    path('me/', MeAPIView.as_view(), name='auth-me'),
    path('refresh/', RefreshTokenAPIView.as_view(), name='auth-refresh'),
    path('menu/', MenuAPIView.as_view(), name='auth-menu'),
    path('permissions/', PermissionsAPIView.as_view(), name='auth-permissions'),
]
