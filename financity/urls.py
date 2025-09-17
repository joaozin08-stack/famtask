# financity/urls.py
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts.views import ParentSignUpView, child_create_view, IndexView, child_logout_view, child_set_password_view, combined_login_view, parent_logout_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', IndexView.as_view(), name='index'),
    path('signup/parent/', ParentSignUpView.as_view(), name='parent_signup'),
    path('signup/child/', child_create_view, name='child_create'),
    path('login/', combined_login_view, name='login'),
    path('logout/', parent_logout_view, name='logout'),
    path('logout/child/', child_logout_view, name='child_logout'),
    path('child/set-password/', child_set_password_view, name='child_set_password'),
    #path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('dashboard/', include('accounts.urls')),
    path('missions/', include('missions.urls', namespace='missions')),
    path('rewards/', include('rewards.urls', namespace='rewards')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)