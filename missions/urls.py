from django.urls import path
from . import views

app_name = 'missions'

urlpatterns = [
    path('create/', views.create_mission_view, name='create'),
    path('<int:pk>/complete/', views.complete_mission_view, name='complete'),
    path('<int:pk>/approve/', views.approve_mission_view, name='approve'),
]
