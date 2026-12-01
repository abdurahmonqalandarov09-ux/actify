from django.urls import path
from .views import *

urlpatterns = [
    path('', home_page, name='home'),
    path('issues/', issue_list, name='issue_list'),
    path('issues/create/', issue_create, name='issue_create'),
    path('issues/<int:id>/', issue_detail, name='issue_detail'),
    path('issues/<int:id>/edit/', issue_update, name='issue_update'),
    path('issues/<int:id>/delete/', issue_delete, name='issue_delete'),
    path('issues/<int:id>/photo/', add_photo, name='add_photo'),
    path('registration/', registration, name='registration'),
    path('confirm_email/', confirm_email, name='confirm_email'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('profile/', profile, name='profile'),
    path('user/<int:id>/', user_profile, name='user_profile'),
]