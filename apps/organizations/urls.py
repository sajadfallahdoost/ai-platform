from django.urls import path, include
from . import views

app_name = 'organizations'

urlpatterns = [
    path('organizations/', views.OrganizationListCreateView.as_view(), name='organization-list'),
    path('organizations/<int:pk>/', views.OrganizationDetailView.as_view(), name='organization-detail'),
    path('organizations/<int:organization_id>/members/', views.OrganizationMemberListCreateView.as_view(), name='member-list'),
    path('organizations/<int:organization_id>/members/<int:pk>/', views.OrganizationMemberDetailView.as_view(), name='member-detail'),
]
