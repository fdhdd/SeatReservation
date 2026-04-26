from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/v1/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/v1/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('api/v1/auth/', include('apps.accounts.urls')),
    path('api/v1/rbac/', include('apps.rbac.urls')),
    path('api/v1/resources/', include('apps.resources.urls')),
    path('api/v1/reservations/', include('apps.reservations.urls')),
    path('api/v1/violations/', include('apps.violations.urls')),
    path('api/v1/notifications/', include('apps.notifications.urls')),
    path('api/v1/assistant/', include('apps.assistant.urls')),
]
