from django.urls import path
from . import views

app_name = 'conversations'

urlpatterns = [
    path('conversations/', views.ConversationListView.as_view(), name='conversation-list'),
    path('conversations/<int:pk>/', views.ConversationDetailView.as_view(), name='conversation-detail'),
    path('conversations/<int:conversation_id>/messages/', views.MessageListView.as_view(), name='message-list'),
    path('conversations/<int:conversation_id>/messages/<int:pk>/', views.MessageDetailView.as_view(), name='message-detail'),
    path('conversations/<int:conversation_id>/send/', views.send_message_view, name='send-message'),
    path('usage-events/', views.UsageEventListView.as_view(), name='usage-events'),
]
