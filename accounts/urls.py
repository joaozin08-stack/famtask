from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('child/<int:pk>/', views.child_detail_view, name='child_detail'),
    path('child/dashboard/', views.child_dashboard_view, name='child_dashboard'),
    path('child/history/', views.child_transaction_history_view, name='child_transaction_history'),
    path('child/<int:pk>/history/', views.transaction_history_view, name='transaction_history'),
]