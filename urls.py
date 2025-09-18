from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from . import views
from accounts.views import more_view
from accounts.views import toggle_follow
from accounts.views import check_unread_messages

from accounts.views import latest_unread_sender
urlpatterns = [
    path('signup/',   views.signup_view,  name='signup'),
    path('login/',    views.login_view,   name='login'),
    path('logout/',   LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('create/',    views.create_post,    name='create_post'),
    path('',           views.login_view,      name='login'),
    path('home/',      views.home_feed,      name='home_feed'),
    path('search/',         views.search_page,    name='search_page'),
    path('search/results/', views.search_results, name='search_results'),
    path('profile/', views.profile, name='my_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<str:username>/', views.view_profile, name='profile'),
    path('follow/<str:username>/',   views.follow_user,   name='follow_user'),
    path('unfollow/<str:username>/', views.unfollow_user, name='unfollow_user'),
    path('messages/', views.message_page, name='inbox'),
    path("search-users/", views.search_users, name="search_users"),  # ✅ User Search API
    path("chat/<str:username>/", views.chat_view, name="chat"),  # ✅ Individual Chat View
    path('send-message/', views.send_message, name='send_message'),
    path('get-messages/', views.get_messages, name='get_messages'),  # ✅ Get Messages API
    path("check-new-messages/", views.check_new_messages, name="check_new_messages"),
    path("mark-message-as-read/", views.mark_message_as_read, name="mark_message_as_read"),  # ✅ Fix: Correctly register API

    path('toggle_follow/<str:username>/', toggle_follow, name='toggle_follow'),
    path('more/', more_view, name='more'),

    path('check-unread/', check_unread_messages, name='check_unread'),
    path('latest-unread/', latest_unread_sender, name='latest_unread'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
