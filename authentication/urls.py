from django.urls import path, include
from .views import (
        RegisterView,
        LoginView,
        MeView,
        CustomTokenRefreshView
)

urlpatterns = [
        path('register/', RegisterView.as_view(), name='register'),
        path('login/', LoginView.as_view(), name='login'),
        path('me/', MeView.as_view(), name='me'),
        path('refresh/', CustomTokenRefreshView.as_view(), name='token_refresh'),
]
