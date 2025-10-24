from django.urls import path
from . import views

app_name = 'subscriptions'

urlpatterns = [
    path('plans/', views.PlanListView.as_view(), name='plan-list'),
    path('plans/<int:pk>/', views.PlanDetailView.as_view(), name='plan-detail'),
    path('subscriptions/', views.SubscriptionListView.as_view(), name='subscription-list'),
    path('subscriptions/<int:pk>/', views.SubscriptionDetailView.as_view(), name='subscription-detail'),
    path('subscriptions/current/', views.current_subscription_view, name='current-subscription'),
    path('subscriptions/<int:subscription_id>/cancel/', views.cancel_subscription_view, name='cancel-subscription'),
    path('wallet/', views.WalletView.as_view(), name='wallet'),
    path('wallet/transactions/', views.WalletTransactionListView.as_view(), name='wallet-transactions'),
]
