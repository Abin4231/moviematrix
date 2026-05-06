from . import views
from django.urls import path


app_name = "crewapp"
urlpatterns = [
    path('dashboard/', views.crew_dashboard, name='dashboard'),
    path('profile/', views.crew_profile, name='crew_profile'),
    path('projects/', views.crew_view_projects, name='crew_projects'),
    path('send-request/<int:project_id>/', views.send_request, name='send_request'),
    path('add-previous-work/', views.add_previous_work, name='add_previous_work'),
    path('add-review/', views.crew_add_review, name='crew_add_review'),
    path('edit-review/<int:review_id>/', views.crew_edit_review, name='crew_edit_review'),
    path('delete-review/<int:review_id>/', views.crew_delete_review, name='crew_delete_review'),
    path('requested-projects/', views.crew_requested_projects, name='crew_requested_projects'),
    path('requested-projects/', views.crew_requested_projects, name='crew_requested_projects'),
    path('project/<int:project_id>/chat/', views.crew_project_chat_room, name='crew_project_chat_room'),
    path('project/<int:project_id>/send-message/', views.crew_send_chat_message, name='crew_send_chat_message'),
    path('all-reviews/', views.view_all_reviews, name='view_all_reviews'),
    path('review/<int:review_id>/', views.review_detail, name='review_detail'),
    
    # Like URLs
    path('review/<int:review_id>/like/', views.toggle_like, name='toggle_like'),
    
    # Comment URLs
    path('review/<int:review_id>/add-comment/', views.add_comment, name='add_review_comment'),
    path('comment/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),
    path('comment/<int:comment_id>/edit/', views.edit_comment, name='edit_comment'),
    path('comment/<int:comment_id>/reply/', views.add_comment_reply, name='add_comment_reply'),

    path('complaints/add/', views.crew_add_complaint, name='crew_add_complaint'),
    path('complaints/edit/<int:complaint_id>/', views.crew_edit_complaint, name='crew_edit_complaint'),
    path('complaints/delete/<int:complaint_id>/', views.crew_delete_complaint, name='crew_delete_complaint'),
]