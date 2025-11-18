from django.urls import path
from . import views
app_name = 'users'

urlpatterns = [
    path('login/', views.LoginViews.as_view(), name='login'),
    path('signup/', views.SignUpView.as_view(), name='signup'),
    path('logout/', views.LogoutView.as_view(), name='logout'),

]