from django.urls import path
from . import views

app_name = 'support'

urlpatterns = [
    path('tickets/', views.SupportTicketListView.as_view(), name='ticket-list'),
    path('tickets/<int:pk>/', views.SupportTicketDetailView.as_view(), name='ticket-detail'),
    path('tickets/<int:ticket_id>/close/', views.close_ticket_view, name='close-ticket'),
    path('tickets/<int:ticket_id>/messages/', views.SupportMessageListView.as_view(), name='message-list'),
    path('audit-logs/', views.AuditLogListView.as_view(), name='audit-log-list'),
]
