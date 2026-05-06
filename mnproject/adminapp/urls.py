from . import views
from django.urls import path

app_name="adminapp"

urlpatterns = [
    path('', views.admindashboard, name='admindashboard'),
    path('manage-directors/', views.manage_directors, name='manage_directors'),
    path("approve-director/<int:id>/", views.approve_director, name="approve_director"),
    path('move-to-pending/<int:id>/', views.move_to_pending, name='move_to_pending'),
    path('add-crew-role/', views.add_crew_role, name='add_crew_role'),
    path('delete-crew-role/<int:role_id>/', views.delete_crew_role, name='delete_crew_role'),
    path('logout/', views.admin_logout, name='admin_logout'),  
    path('projects/', views.admin_view_projects, name='admin_view_projects'),
    path('update-project-status/', views.update_project_status, name='update_project_status'),

    path('complaints/', views.admin_complaints, name='admin_complaints'),
    path('complaints/reply/<int:complaint_id>/', views.admin_reply_complaint, name='admin_reply_complaint'),
    path('report/', views.admin_report, name='admin_report'),
   
]
