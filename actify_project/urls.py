from django.urls import path
from .views import *

urlpatterns = [
    path('', home_page, name='home'),
    path('issues/', issue_list, name='issue_list'),
    path('issues/create/', issue_create, name='issue_create'),
    path('issues/<int:id>/', issue_detail, name='issue_detail'),
    path('issues/<int:id>/edit/', issue_update, name='issue_update'),
    path('issues/<int:id>/delete/', issue_delete, name='issue_delete'),
    path('issues/<int:id>/take/', take_issue, name='take_issue'),
    path('issues/<int:id>/release/', release_issue, name='release_issue'),
    path('issues/<int:id>/status/', change_status, name='change_status'),
    path('issues/<int:id>/comment/', add_comment, name='add_comment'),
    path('issues/<int:id>/photo/', add_photo, name='add_photo'),
    path('my/', my_issues, name='my_issues'),
    path('registration/', registration, name='registration'),
    path('confirm_email/', confirm_email, name='confirm_email'),
    path('login/', login_user, name='login'),
    path('logout/', logout_user, name='logout'),
    path('profile/', profile, name='profile'),
    path('user/<int:id>/', user_profile, name='user_profile'),
    path('users/', users_list, name='users_list'),
    path('users/<int:id>/block/', block_user, name='block_user'),
    path('categories/', category_list, name='category_list'),
    path('categories/<int:id>/delete/', category_delete, name='category_delete'),
    path('profile/', profile, name='profile'),
    path('edit_profile/', edit_profile, name='edit_profile')
    
]