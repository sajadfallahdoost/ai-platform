from django.urls import path
from . import views

app_name = 'bots'

urlpatterns = [
    path('bot-templates/', views.BotTemplateListView.as_view(), name='bot-template-list'),
    path('bot-templates/public/', views.PublicBotTemplateListView.as_view(), name='public-bot-template-list'),
    path('bot-templates/<int:pk>/', views.BotTemplateDetailView.as_view(), name='bot-template-detail'),
    path('bot-templates/<int:bot_template_id>/fork/', views.fork_bot_template_view, name='fork-bot-template'),
    path('conversations/<int:conversation_id>/bots/', views.ConversationBotListView.as_view(), name='conversation-bot-list'),
    path('conversations/<int:conversation_id>/bots/<int:pk>/', views.ConversationBotDetailView.as_view(), name='conversation-bot-detail'),
]
