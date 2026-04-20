from django.urls import path

from .views import (
    ViolationUserFreezeAPIView,
    ViolationUserListAPIView,
    ViolationUserUnfreezeAPIView,
)


urlpatterns = [
    path('users/', ViolationUserListAPIView.as_view(), name='violation-user-list'),
    path('users/<int:user_id>/freeze/', ViolationUserFreezeAPIView.as_view(), name='violation-user-freeze'),
    path('users/<int:user_id>/unfreeze/', ViolationUserUnfreezeAPIView.as_view(), name='violation-user-unfreeze'),
]
