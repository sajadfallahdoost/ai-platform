from django.urls import path
from . import views

app_name = 'providers'

urlpatterns = [
    path('providers/', views.ProviderListView.as_view(), name='provider-list'),
    path('models/', views.ModelListView.as_view(), name='model-list'),
    path('models/available/', views.available_models_view, name='available-models'),
    path('models/<int:pk>/', views.ModelDetailView.as_view(), name='model-detail'),
    path('models/<int:model_id>/capabilities/', views.ModelCapabilityListCreateView.as_view(), name='model-capabilities'),
    path('models/<int:model_id>/pricing/', views.ModelPricingListCreateView.as_view(), name='model-pricing'),
]
