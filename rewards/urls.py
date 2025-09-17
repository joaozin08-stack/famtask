from django.urls import path
from . import views

app_name = 'rewards'

urlpatterns = [
    path('create/', views.create_reward_view, name='create'),
    path('redeem/<int:pk>/', views.redeem_reward_view, name='redeem'),
    path('child-redeem/<int:pk>/', views.child_redeem_reward_view, name='child_redeem'),
]
