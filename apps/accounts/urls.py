from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('auth/register/', views.UserRegistrationView.as_view(), name='register'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/profile/', views.UserProfileView.as_view(), name='profile'),
    path('auth/api-keys/', views.APIKeyListCreateView.as_view(), name='api-keys'),
    path('auth/api-keys/<int:pk>/', views.APIKeyDetailView.as_view(), name='api-key-detail'),
]
