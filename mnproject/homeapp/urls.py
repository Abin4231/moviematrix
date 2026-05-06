from . import views
from django.urls import path

urlpatterns = [
    path('',views.index, name='index'),
    path("register/", views.user_registration, name="register"),
    path("login/", views.login_view, name="login"),
    path("director/register/", views.director_registration, name="director_register"),
    path('', views.index, name='home'),
    path('', views.logout_view, name='logout_view'),
]