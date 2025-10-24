from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('payments/', views.PaymentListView.as_view(), name='payment-list'),
    path('payments/<int:pk>/', views.PaymentDetailView.as_view(), name='payment-detail'),
    path('invoices/', views.InvoiceListView.as_view(), name='invoice-list'),
    path('coupons/', views.CouponListView.as_view(), name='coupon-list'),
    path('coupons/<int:pk>/', views.CouponDetailView.as_view(), name='coupon-detail'),
    path('coupons/validate/', views.validate_coupon_view, name='validate-coupon'),
    path('coupons/redeem/', views.redeem_coupon_view, name='redeem-coupon'),
    path('redemptions/', views.RedemptionListView.as_view(), name='redemption-list'),
]
