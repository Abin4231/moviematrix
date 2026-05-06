from . import views
from django.urls import path


app_name = "director"
urlpatterns = [
    path("dashboard/", views.director_dashboard, name="dashboard"),
    path('create-project/', views.create_project, name='create_project'),
    path("project/delete/<int:id>/", views.delete_project, name="delete_project"),
    path("project/status/<int:id>/", views.toggle_project_status, name="toggle_project_status"),
    path("project/edit/<int:id>/", views.edit_project, name="edit_project"),
    path('profile/', views.profile, name='profile'),
    path('crew-requests/', views.view_requests, name='view_requests'),
    path('update-request-status/', views.update_request_status, name='update_request_status'),
    path('add-review/', views.director_add_review, name='add_review'),
    path('edit-review/<int:review_id>/', views.edit_review, name='edit_review'),
    path('delete-review/<int:review_id>/', views.delete_review, name='delete_review'),
    path('project/<int:project_id>/start-chat/', views.start_project_chat, name='start_project_chat'),
    path('project/<int:project_id>/chat/', views.project_chat_room, name='project_chat_room'),
    path('project/<int:project_id>/send-message/', views.send_chat_message, name='send_chat_message'),
    path('crew-works/<int:crew_id>/', views.crew_previous_works, name='crew_previous_works'),
   
    path('all-reviews/', views.director_view_all_reviews, name='director_view_all_reviews'),
    path('review/<int:review_id>/', views.director_review_detail, name='director_review_detail'),
    
    # Like URLs
    path('review/<int:review_id>/like/', views.director_toggle_like, name='director_toggle_like'),
    
    # Comment URLs
    path('review/<int:review_id>/add-comment/', views.director_add_comment, name='director_add_review_comment'),
    path('comment/<int:comment_id>/delete/', views.director_delete_comment, name='director_delete_comment'),
    path('comment/<int:comment_id>/edit/', views.director_edit_comment, name='director_edit_comment'),
    path('comment/<int:comment_id>/reply/', views.director_add_comment_reply, name='director_add_comment_reply'),

    path('complaints/', views.director_complaints, name='director_complaints'),
    path('complaints/add/', views.director_add_complaint, name='director_add_complaint'),
    path('complaints/edit/<int:complaint_id>/', views.director_edit_complaint, name='director_edit_complaint'),
    path('complaints/delete/<int:complaint_id>/', views.director_delete_complaint, name='director_delete_complaint'),

    


]

