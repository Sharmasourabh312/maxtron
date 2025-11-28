from django.urls import path
from . import views

urlpatterns = [
    path('auth/signup/', views.signup, name='signup'),
    path('auth/login/', views.login, name='login'),
    path('plans/', views.PlanListAPIView.as_view(), name='plan-list'),
    path('plans/<int:pk>/', views.PlanDetailAPIView.as_view(), name='plan-detail'),
    path('subscribe/', views.create_subscription, name='create-subscription'),
    path('subscription/current/', views.current_subscription, name='current-subscription'),
    path('webhook/payment-success/', views.payment_webhook, name='payment-webhook'),
    path('admin/users/', views.admin_users_list, name='admin-users'),
    path('admin/subscriptions/expired/', views.admin_expired_subscriptions, name='admin-expired-subscriptions'),
]

