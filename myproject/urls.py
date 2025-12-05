from django.contrib import admin
from django.urls import path
from myapp import views   # Import views from the correct app
from django.contrib.auth import views as auth_views



urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.lms_assist_hub, name='lms_assist_hub'),
    path('user-login/', views.user_login, name='user_login'),
    path("register/", views.register, name="register"),
    path('logout/', views.user_logout, name='logout'),
    path("raise-ticket/", views.raise_ticket, name="raise_ticket"),
    path('agent-login/', views.agent_login, name='agent_login'),
    path('user-info/', views.user_info, name='user_info'),
    path("track-tickets/", views.track_tickets, name="track_tickets"),
    path("search-ticket-status/<str:ticket_id>/", views.search_ticket_status, name="search_ticket_status"),
    path('agent-dashboard/', views.agent_dashboard, name='agent_dashboard'),
    path("logout/",views.user_logout, name="logout"),
    path("ticket/<str:ticket_id>/", views.ticket_detail, name="ticket_detail"),

#admin dashboard
    path("admin_login/", views.admin_login, name="admin_login"), 
    path("admin_dashboard/", views.admin_dashboard, name="admin_dashboard"),  # ✅ Admin Dashboard
    path("ticket/<str:ticket_id>/",views. ticket_detail_admin, name="ticket_detail_admin"),  #  # ✅ Ticket Detail
    path("user_detail_admin/<int:user_id>/", views.user_detail_admin, name="user_detail_admin"),  # ✅ Correct pattern
    path("add-agent/", views.add_agent, name="add_agent"),  # ✅ Add Agent
    path("tickets/", views.ad_ticket_list, name="ad_ticket_list"),
    path("users/", views.ad_user_list, name="ad_user_list"),
    path('delete_ticket/<str:ticket_id>/', views.delete_ticket, name='delete_ticket'),
    

]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # ✅ Serve media files locally

