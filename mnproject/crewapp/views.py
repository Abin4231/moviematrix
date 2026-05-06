from django.shortcuts import render, redirect
from django.contrib import messages
from .models import user,request
from adminapp.models import CrewRole
from director.models import project, ProjectRequirements
from adminapp.models import CrewRole
from .models import CrewPreviousWork,review
from django.shortcuts import render, redirect, get_object_or_404
def crew_dashboard(request):
    # Template path without the extra app folder
    return render(request, 'crewdashboard.html')

def crew_profile(request):
    login_id = request.session.get('login_id')

    if not login_id:
        messages.error(request, "Please login first.")
        return redirect('login')

    crew_user, created = user.objects.get_or_create(
        login_id_id=login_id,
        defaults={
            'name': '',
            'phone': '',
            'address': '',
            'skills': '',
            'experience_years': 0,
        }
    )

    if request.method == 'POST':
        if 'profile_image' in request.FILES:
            crew_user.profile_image = request.FILES['profile_image']

        if 'demo_reel' in request.FILES:
            crew_user.demo_reel = request.FILES['demo_reel']

        crew_user.name = request.POST.get('name', crew_user.name)
        crew_user.phone = request.POST.get('phone', crew_user.phone)
        crew_user.address = request.POST.get('address', crew_user.address)
        crew_user.skills = request.POST.get('skills', crew_user.skills)

        exp = request.POST.get('experience_years')
        crew_user.experience_years = int(exp) if exp else 0

        crew_role_id = request.POST.get('crew_role')
        if crew_role_id:
            crew_user.crew_role_id = crew_role_id

        crew_user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('crewapp:crew_profile')

    roles = CrewRole.objects.all()

    return render(request, 'crewprofile.html', {
        'crew_user': crew_user,
        'roles': roles
    })



def crew_view_projects(request):

    login_id = request.session.get('login_id')
    if not login_id:
        return redirect('login')

    try:
        crew = user.objects.get(login_id_id=login_id)
    except user.DoesNotExist:
        return redirect('crew_profile')

    crew_role = None
    if crew.crew_role:
        crew_role = crew.crew_role.role_name

    # ✅ Only ACTIVE projects
    projects = project.objects.filter(status="active").order_by('-created_at')

    project_data = []

    for proj in projects:

        # ✅ Only ACTIVE requirements
        requirements = ProjectRequirements.objects.filter(
            project_id=proj,
            status="active"
        )

        project_data.append({
            "project": proj,
            "requirements": requirements
        })

    return render(request, "crew_view_projects.html", {
        "project_data": project_data,
        "crew_role": crew_role
    })

def send_request(request_obj, project_id):

    login_id = request_obj.session.get('login_id')

    if not login_id:
        return redirect('login')

    crew = user.objects.get(login_id_id=login_id)

    request.objects.create(
        project_id_id=project_id,
        crew_id=crew,
        status="Pending"
    )

    messages.success(request_obj, "Request sent successfully!")

    return redirect('crewapp:crew_projects')

def add_previous_work(request):

    login_id = request.session.get('login_id')

    if not login_id:
        return redirect('login')

    crew = user.objects.get(login_id_id=login_id)

    if request.method == "POST":
        title = request.POST.get('work_title')
        role = request.POST.get('role_done')
        desc = request.POST.get('description')
        year = request.POST.get('completed_year')
        image = request.FILES.get('work_image')

        CrewPreviousWork.objects.create(
            crew=crew,
            work_title=title,
            role_done=role,
            description=desc,
            completed_year=year,
            work_image=image
        )

        messages.success(request, "Previous work added successfully!")
        return redirect('crewapp:add_previous_work')

    # 👇 fetch uploaded works
    works = CrewPreviousWork.objects.filter(crew=crew).order_by('-added_at')

    return render(request, 'add_previous_work.html', {'works': works})

def crew_add_review(request):
    """Add a movie review from crew side"""
    login_id = request.session.get('login_id')

    if not login_id:
        return redirect('login')

    # Get all reviews for the current user (crew member)
    user_reviews = review.objects.filter(reviewer_id=login_id).order_by('-created_at')

    if request.method == "POST":
        movie_title = request.POST.get('movie_title')
        release_year = request.POST.get('release_year')
        rating = request.POST.get('rating')
        review_text = request.POST.get('review_text')
        movie_poster = request.FILES.get('movie_poster')

        # Create new review
        review.objects.create(
            movie_title=movie_title,
            release_year=release_year,
            rating=rating,
            review_text=review_text,
            movie_poster=movie_poster,
            reviewer_id=login_id
        )

        messages.success(request, "Review Added Successfully 🎬")
        return redirect('crewapp:crew_add_review')

    # Pass user reviews to the template
    context = {
        'reviews': user_reviews
    }
    return render(request, 'crew_add_review.html', context)
def crew_edit_review(request, review_id):
    """Edit a movie review"""
    login_id = request.session.get('login_id')

    if not login_id:
        return redirect('login')

    # Get the review to edit (ensure it belongs to the current user)
    review_obj = get_object_or_404(review, review_id=review_id, reviewer_id=login_id)

    if request.method == "POST":
        review_obj.movie_title = request.POST.get('movie_title')
        review_obj.release_year = request.POST.get('release_year')
        review_obj.rating = request.POST.get('rating')
        review_obj.review_text = request.POST.get('review_text')
        
        # Update poster if new one uploaded
        if request.FILES.get('movie_poster'):
            review_obj.movie_poster = request.FILES.get('movie_poster')
        
        review_obj.save()
        messages.success(request, "Review Updated Successfully ✏️")
        return redirect('crewapp:crew_add_review')

    context = {
        'review': review_obj
    }
    return render(request, 'crew_edit_review.html', context)


def crew_delete_review(request, review_id):
    """Delete a movie review"""
    login_id = request.session.get('login_id')

    if not login_id:
        return redirect('login')

    if request.method == "POST":
        # Get the review to delete (ensure it belongs to the current user)
        review_obj = get_object_or_404(review, review_id=review_id, reviewer_id=login_id)
        review_obj.delete()
        messages.success(request, "Review Deleted Successfully 🗑️")

    return redirect('crewapp:crew_add_review')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import user, request as RequestModel
from director.models import ProjectChatGroup  # Import the chat group model

def crew_requested_projects(request):
    """View projects that the crew member has requested to join"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    # Get the crew member's profile
    try:
        crew_member = user.objects.get(login_id_id=login_id)
    except user.DoesNotExist:
        messages.error(request, "Crew profile not found")
        return redirect('crewapp:crew_profile')
    
    # Get all requests made by this crew member
    crew_requests = RequestModel.objects.filter(
        crew_id=crew_member
    ).select_related('project_id').order_by('-requested_at')
    
    # Get IDs of projects that have an active chat group
    project_ids_with_chat = []
    for req in crew_requests:
        if ProjectChatGroup.objects.filter(project=req.project_id).exists():
            project_ids_with_chat.append(req.project_id.id)
    
    # Count requests by status
    pending_count = crew_requests.filter(status="Pending").count()
    approved_count = crew_requests.filter(status="Approved").count()
    rejected_count = crew_requests.filter(status="Rejected").count()
    
    context = {
        'requests': crew_requests,
        'total_requests': crew_requests.count(),
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'crew_member': crew_member,
        'project_ids_with_chat': project_ids_with_chat,  # List of project IDs with chat
    }
    
    return render(request, 'crew_requested_projects.html', context)


def crew_project_chat_room(request, project_id):
    """Display the chat room for a project (crew side)"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    # Get the project
    from .models import project
    project_obj = get_object_or_404(project, id=project_id)
    
    # Check if crew member is approved for this project
    try:
        crew_member = user.objects.get(login_id_id=login_id)
        is_approved = RequestModel.objects.filter(
            project_id=project_obj,
            crew_id=crew_member,
            status="Approved"
        ).exists()
        
        if not is_approved:
            messages.error(request, "You don't have access to this chat")
            return redirect('crewapp:crew_requested_projects')
    except user.DoesNotExist:
        messages.error(request, "Crew profile not found")
        return redirect('crewapp:dashboard')
    
    # Get or create chat group
    chat_group, _ = ProjectChatGroup.objects.get_or_create(project=project_obj)
    
    # Get all messages for this chat
    from director.models import ProjectChatMessage
    messages_list = ProjectChatMessage.objects.filter(
        chat_group=chat_group
    ).order_by('created_at')
    
    context = {
        'project': project_obj,
        'chat_group': chat_group,
        'messages': messages_list,
        'crew_member': crew_member,
    }
    
    return render(request, 'crew_project_chat_room.html', context)


def crew_send_chat_message(request, project_id):
    """Send a message in the chat room (crew side)"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)
    
    try:
        import json
        from django.http import JsonResponse
        from director.models import ProjectChatGroup, ProjectChatMessage
        from .models import project, user
        
        # Get message from POST data
        message_text = request.POST.get('message', '').strip()
        
        if not message_text:
            return JsonResponse({'success': False, 'error': 'Message cannot be empty'})
        
        # Get the project and chat group
        project_obj = get_object_or_404(project, id=project_id)
        chat_group = ProjectChatGroup.objects.get(project=project_obj)
        
        # Get sender info
        crew_member = user.objects.get(login_id_id=login_id)
        sender_name = crew_member.name
        sender_type = "crew"
        
        # Create message
        message = ProjectChatMessage.objects.create(
            chat_group=chat_group,
            sender_login_id=login_id,
            sender_name=sender_name,
            sender_type=sender_type,
            message=message_text
        )
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'text': message.message,
                'sender_name': message.sender_name,
                'sender_type': message.sender_type,
                'created_at': message.created_at.strftime('%I:%M %p'),
                'is_own': True
            }
        })
        
    except ProjectChatGroup.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Chat group not found'}, status=404)
    except user.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'User not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.core.paginator import Paginator
from .models import review, ReviewLike, ReviewComment, user, login
from homeapp.models import director

# ==================== ALL REVIEWS VIEW ====================

from django.core.paginator import Paginator

def view_all_reviews(request):
    """Fetch and display all reviews except current user's review (safe version)"""
    
    login_id = request.session.get('login_id')

    # Safe filtering
    if login_id:
        all_reviews = review.objects.exclude(reviewer_id=login_id)\
                                    .select_related('reviewer')\
                                    .order_by('-created_at')
    else:
        all_reviews = review.objects.all()\
                                    .select_related('reviewer')\
                                    .order_by('-created_at')

    # Process reviews
    for rev in all_reviews:
        rev.likes_count = ReviewLike.objects.filter(review=rev).count()

        rev.comment_count = ReviewComment.objects.filter(
            review=rev,
            parent__isnull=True
        ).count()

        # Get reviewer info
        try:
            user_obj = user.objects.get(login_id=rev.reviewer)
            rev.reviewer_name = user_obj.name
            rev.reviewer_type = "Crew"
            rev.reviewer_profile_image = user_obj.profile_image.url if user_obj.profile_image else None

        except user.DoesNotExist:
            try:
                director_obj = director.objects.get(login_id=rev.reviewer)
                rev.reviewer_name = director_obj.name
                rev.reviewer_type = "Director"
                rev.reviewer_profile_image = director_obj.profile_image.url if director_obj.profile_image else None

            except director.DoesNotExist:
                rev.reviewer_name = rev.reviewer.email or "Movie Enthusiast"
                rev.reviewer_type = "Member"
                rev.reviewer_profile_image = None

    # Reviews liked by logged-in user
    user_liked_reviews = []
    if login_id:
        user_liked_reviews = ReviewLike.objects.filter(user_id=login_id)\
                                               .values_list('review_id', flat=True)

    # Pagination
    paginator = Paginator(all_reviews, 9)
    page_number = request.GET.get('page', 1)
    page_reviews = paginator.get_page(page_number)

    context = {
        'reviews': page_reviews,
        'total_reviews': all_reviews.count(),
        'login_id': login_id,
        'user_liked_reviews': list(user_liked_reviews),
    }

    return render(request, 'all_reviews.html', context)

# ==================== REVIEW DETAIL VIEW ====================

def review_detail(request, review_id):
    """Display a single review with comments"""

    login_id = request.session.get('login_id')

    # Get review
    review_obj = get_object_or_404(
        review.objects.select_related('reviewer'),
        review_id=review_id
    )

    # Likes count
    likes_count = ReviewLike.objects.filter(review=review_obj).count()

    # Check if current user liked
    user_liked = False
    if login_id:
        user_liked = ReviewLike.objects.filter(
            review=review_obj,
            user_id=login_id
        ).exists()

    # Get reviewer details
    try:
        user_obj = user.objects.get(login_id=review_obj.reviewer)
        review_obj.reviewer_name = user_obj.name
        review_obj.reviewer_type = "Crew"
        review_obj.reviewer_profile_image = (
            user_obj.profile_image.url if user_obj.profile_image else None
        )

    except user.DoesNotExist:
        try:
            director_obj = director.objects.get(login_id=review_obj.reviewer)
            review_obj.reviewer_name = director_obj.name
            review_obj.reviewer_type = "Director"
            review_obj.reviewer_profile_image = (
                director_obj.profile_image.url if director_obj.profile_image else None
            )

        except director.DoesNotExist:
            review_obj.reviewer_name = review_obj.reviewer.username
            review_obj.reviewer_type = "Member"
            review_obj.reviewer_profile_image = None

    # Get top level comments
    comments = ReviewComment.objects.filter(
        review=review_obj,
        parent__isnull=True
    ).select_related('user').order_by('-created_at')

    # Process comments and replies
    for comment in comments:

        # comment user name
        comment.user_name = get_user_name(comment.user.id)

        # get replies
        comment.replies_list = ReviewComment.objects.filter(
            parent=comment
        ).select_related('user').order_by('created_at')

        # process replies
        for reply in comment.replies_list:
            reply.user_name = get_user_name(reply.user.id)

    # Total comments
    total_comments = ReviewComment.objects.filter(
        review=review_obj
    ).count()

    context = {
        'review': review_obj,
        'likes_count': likes_count,
        'user_liked': user_liked,
        'comments': comments,
        'total_comments': total_comments,
        'login_id': login_id,
    }

    return render(request, 'review_detail.html', context)

def get_user_name(user_obj):
    """Get user name from user or director model"""
    try:
        crew = user.objects.get(login_id=user_obj)
        return crew.name
    except user.DoesNotExist:
        try:
            dir_obj = director.objects.get(login_id=user_obj)
            return dir_obj.name
        except director.DoesNotExist:
            return user_obj.email or "User"


def get_user_profile_image(user_obj):
    """Get user profile image from user or director model"""
    try:
        crew = user.objects.get(login_id=user_obj)
        return crew.profile_image.url if crew.profile_image else None
    except user.DoesNotExist:
        try:
            dir_obj = director.objects.get(login_id=user_obj)
            return dir_obj.profile_image.url if dir_obj.profile_image else None
        except director.DoesNotExist:
            return None


# ==================== LIKE FUNCTIONALITY ====================

from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from .models import review, login, ReviewLike # Ensure ReviewLike is imported

def toggle_like(request, review_id):
    """Toggle like/unlike for a review"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)
    
    try:
        review_obj = get_object_or_404(review, review_id=review_id)
        
        # CHANGED: from 'login_id=login_id' to 'id=login_id'
        user_obj = get_object_or_404(login, id=login_id)
        
        # Check if like exists
        like = ReviewLike.objects.filter(review=review_obj, user=user_obj).first()
        
        if like:
            like.delete()
            liked = False
        else:
            ReviewLike.objects.create(review=review_obj, user=user_obj)
            liked = True
        
        likes_count = ReviewLike.objects.filter(review=review_obj).count()
        
        return JsonResponse({
            'success': True,
            'liked': liked,
            'likes_count': likes_count,
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

# ==================== COMMENT FUNCTIONALITY ====================

def add_comment(request, review_id):
    """Add a comment to a review"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to comment')
        return redirect('login')
    
    if request.method == 'POST':
        comment_text = request.POST.get('comment_text', '').strip()
        
        if not comment_text:
            messages.error(request, 'Comment cannot be empty')
            return redirect('crewapp:review_detail', review_id=review_id)  # FIXED: redirect to review_detail
        
        try:
            review_obj = get_object_or_404(review, review_id=review_id)
            user_obj = get_object_or_404(login, id=session_login_id)
            
            ReviewComment.objects.create(
                review=review_obj,
                user=user_obj,
                comment_text=comment_text
            )
            
            messages.success(request, 'Comment added successfully')
            return redirect('crewapp:review_detail', review_id=review_id)  # FIXED: redirect to review_detail
            
        except Exception as e:
            messages.error(request, f'Error adding comment: {str(e)}')
            return redirect('crewapp:review_detail', review_id=review_id)  # FIXED: redirect to review_detail
    
    return redirect('crewapp:review_detail', review_id=review_id)  # FIXED: redirect to review_detail


def add_comment_reply(request, comment_id):
    """Add a reply to a comment"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to reply')
        return redirect('login')
    
    if request.method == 'POST':
        reply_text = request.POST.get('comment_text', '').strip()
        
        if not reply_text:
            messages.error(request, 'Reply cannot be empty')
            return redirect(request.META.get('HTTP_REFERER', 'crewapp:view_all_reviews'))
        
        try:
            parent_comment = get_object_or_404(
                ReviewComment.objects.select_related('review'), 
                comment_id=comment_id
            )
            user_obj = get_object_or_404(login, id=session_login_id)
            
            ReviewComment.objects.create(
                review=parent_comment.review,
                user=user_obj,
                comment_text=reply_text,
                parent=parent_comment
            )
            
            messages.success(request, 'Reply added successfully')
            # FIXED: redirect to the review detail page
            return redirect('crewapp:review_detail', review_id=parent_comment.review.review_id)
            
        except Exception as e:
            messages.error(request, f'Error adding reply: {str(e)}')
            if parent_comment:
                return redirect('crewapp:review_detail', review_id=parent_comment.review.review_id)
            return redirect('crewapp:view_all_reviews')
    
    return redirect(request.META.get('HTTP_REFERER', 'crewapp:view_all_reviews'))
def delete_comment(request, comment_id):
    """Delete a comment (only by owner)"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to delete comments')
        return redirect('login')
    
    if request.method == 'POST':
        try:
            comment = get_object_or_404(
                ReviewComment.objects.select_related('review'), 
                comment_id=comment_id
            )
            
            if comment.user.id == session_login_id:
                review_id = comment.review.review_id
                comment.delete()
                messages.success(request, 'Comment deleted successfully')
                return redirect('crewapp:review_detail', review_id=review_id)  # FIXED: redirect to review_detail
            else:
                messages.error(request, 'You can only delete your own comments')
                return redirect('crewapp:review_detail', review_id=comment.review.review_id)  # FIXED
                
        except Exception as e:
            messages.error(request, f'Error deleting comment: {str(e)}')
            return redirect('crewapp:view_all_reviews')
    
    return redirect('crewapp:view_all_reviews')


def edit_comment(request, comment_id):
    """Edit a comment (only by owner)"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to edit comments')
        return redirect('login')
    
    if request.method == 'POST':
        comment_text = request.POST.get('comment_text', '').strip()
        
        if not comment_text:
            messages.error(request, 'Comment cannot be empty')
            return redirect(request.META.get('HTTP_REFERER', 'crewapp:view_all_reviews'))
        
        try:
            comment = get_object_or_404(
                ReviewComment.objects.select_related('review'), 
                comment_id=comment_id
            )
            
            if comment.user.id == session_login_id:
                comment.comment_text = comment_text
                comment.save()
                messages.success(request, 'Comment updated successfully')
                return redirect('crewapp:review_detail', review_id=comment.review.review_id)  # FIXED
            else:
                messages.error(request, 'You can only edit your own comments')
                return redirect('crewapp:review_detail', review_id=comment.review.review_id)  # FIXED
                
        except Exception as e:
            messages.error(request, f'Error editing comment: {str(e)}')
            return redirect('crewapp:view_all_reviews')
    
    return redirect(request.META.get('HTTP_REFERER', 'crewapp:view_all_reviews'))

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from adminapp.models import Complaint
from homeapp.models import login

def crew_add_complaint(request):
    """Add a new complaint and display all complaints for the user"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    # Get all complaints for this user
    complaints = Complaint.objects.filter(login_id=login_id).order_by('-complaint_date')
    
    if request.method == 'POST':
        complaint_type = request.POST.get('complaint_type')
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not subject or not message:
            messages.error(request, 'Subject and message are required')
            return redirect('crewapp:crew_add_complaint')
        
        try:
            user_login = login.objects.get(id=login_id)
            
            Complaint.objects.create(
                login_id=user_login,
                complaint_type=complaint_type,
                subject=subject,
                message=message,
                status='pending'
            )
            
            messages.success(request, 'Complaint submitted successfully!')
            return redirect('crewapp:crew_add_complaint')  # Redirect back to same page
            
        except Exception as e:
            messages.error(request, f'Error submitting complaint: {str(e)}')
            return redirect('crewapp:crew_add_complaint')
    
    # Count complaints by status for stats
    total_complaints = complaints.count()
    pending_count = complaints.filter(status='pending').count()
    resolved_count = complaints.filter(status='resolved').count()
    in_progress_count = complaints.filter(status='in_progress').count()
    
    context = {
        'complaint_types': Complaint.COMPLAINT_TYPES,
        'complaints': complaints,  # Pass all complaints to template
        'total_complaints': total_complaints,
        'pending_count': pending_count,
        'resolved_count': resolved_count,
        'in_progress_count': in_progress_count,
    }
    
    return render(request, 'aadd_complaint.html', context)


def crew_edit_complaint(request, complaint_id):
    """Edit a pending complaint"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    complaint = get_object_or_404(
        Complaint,
        complaint_id=complaint_id,
        login_id=login_id
    )
    
    # Only allow editing if complaint is still pending
    if complaint.status != 'pending':
        messages.error(request, 'Only pending complaints can be edited')
        return redirect('crewapp:dashboard')
    
    if request.method == 'POST':
        complaint_type = request.POST.get('complaint_type')
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not subject or not message:
            messages.error(request, 'Subject and message are required')
            return redirect('crewapp:crew_edit_complaint', complaint_id=complaint_id)
        
        try:
            complaint.complaint_type = complaint_type
            complaint.subject = subject
            complaint.message = message
            complaint.save()
            
            messages.success(request, 'Complaint updated successfully!')
            return redirect('crewapp:crew_add_complaint')  # Redirect to add page to show message
            
        except Exception as e:
            messages.error(request, f'Error updating complaint: {str(e)}')
            return redirect('crewapp:crew_edit_complaint', complaint_id=complaint_id)
    
    context = {
        'complaint': complaint,
        'complaint_types': Complaint.COMPLAINT_TYPES,
    }
    
    return render(request, 'edit_complaint.html', context)


def crew_delete_complaint(request, complaint_id):
    """Delete a pending complaint"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    if request.method == 'POST':
        complaint = get_object_or_404(
            Complaint,
            complaint_id=complaint_id,
            login_id=login_id
        )
        
        # Only allow deletion if complaint is still pending
        if complaint.status != 'pending':
            messages.error(request, 'Only pending complaints can be deleted')
            return redirect('crewapp:dashboard')
        
        try:
            subject = complaint.subject
            complaint.delete()
            messages.success(request, f'Complaint "{subject}" deleted successfully!')
            
        except Exception as e:
            messages.error(request, f'Error deleting complaint: {str(e)}')
    
    return redirect('crewapp:crew_add_complaint')  # Redirect to add page to show message