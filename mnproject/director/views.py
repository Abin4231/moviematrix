from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import project, ProjectRequirements
from homeapp.models import director
from adminapp.models import CrewRole
from django.contrib import messages
from crewapp.models import request 
from django.shortcuts import render, redirect, get_object_or_404
from .models import project, ProjectRequirements
from crewapp.models import review

def director_dashboard(request):
    return render(request, 'directordashboard.html')

def create_project(request):
    login_id = request.session.get('login_id')
    if not login_id:
        return redirect('login')

    try:
        director_obj = director.objects.get(login_id_id=login_id)
    except director.DoesNotExist:
        return HttpResponse("Director profile not found")

    existing_projects = project.objects.filter(
        director_id=director_obj
    ).prefetch_related('projectrequirements_set').order_by('-created_at')

    crew_roles = CrewRole.objects.all()
    show_success = request.session.pop('project_created', False)

    if request.method == "POST":
        title = request.POST.get("title")
        genre = request.POST.get("genre")
        description = request.POST.get("description")
        project_image = request.FILES.get("project_image")

        # 🔴 CREATE PROJECT AS INACTIVE
        proj = project.objects.create(
            director_id=director_obj,
            title=title,
            genre=genre,
            description=description,
            project_image=project_image,
            status="inactive"
        )

        roles = request.POST.getlist("role_required[]")
        counts = request.POST.getlist("count_required[]")

        for role, count in zip(roles, counts):
            if role and count:
                ProjectRequirements.objects.create(
                    project_id=proj,
                    role_required=role,
                    count_required=int(count),
                    status="inactive"
                )

        request.session['project_created'] = True
        return redirect('director:create_project')

    return render(request, "create_project.html", {
        "existing_projects": existing_projects,
        "crew_roles": crew_roles,
        "show_success": show_success
    })

def delete_project(request, id):
    project.objects.filter(id=id).delete()
    return redirect('director:create_project')
def toggle_project_status(request, id):
    proj = project.objects.get(id=id)

    if proj.status == "active":
        proj.status = "inactive"
    else:
        proj.status = "active"

    proj.save()
    return redirect('director:create_project')

def edit_project(request, id):
    proj = get_object_or_404(project, id=id)

    crew_roles = CrewRole.objects.all()
    requirements = ProjectRequirements.objects.filter(project_id=proj)

    if request.method == "POST":
        # Update project fields
        proj.title = request.POST.get("title")
        proj.genre = request.POST.get("genre")
        proj.description = request.POST.get("description")

        if 'project_image' in request.FILES:
            proj.project_image = request.FILES['project_image']

        proj.save()

        # Reset crew requirements
        ProjectRequirements.objects.filter(project_id=proj).delete()

        roles = request.POST.getlist("role_required[]")
        counts = request.POST.getlist("count_required[]")
        statuses = request.POST.getlist("status[]")  # Added status field

        for role, count, status in zip(roles, counts, statuses):
            if role and count:
                ProjectRequirements.objects.create(
                    project_id=proj,
                    role_required=role,
                    count_required=int(count),
                    status=status  # Use status from form
                )

        return redirect('director:create_project')

    return render(request, "edit_project.html", {
        "proj": proj,
        "crew_roles": crew_roles,
        "requirements": requirements
    })


def profile(request):
    # Step 1: get login_id from session
    login_id = request.session.get('login_id')  
    if not login_id:
        # Only redirect if user is really not logged in
        messages.error(request, 'Please login first.')
        return redirect('login')

    # Step 2: get director object
    try:
        director_obj = director.objects.get(login_id_id=login_id)
    except director.DoesNotExist:
        messages.error(request, 'Director profile not found')
        return redirect('login')

    # Step 3: handle POST
    if request.method == 'POST':
        if 'profile_image' in request.FILES:
            director_obj.profile_image = request.FILES['profile_image']

        director_obj.name = request.POST.get('name', director_obj.name)
        director_obj.experience = request.POST.get('experience', director_obj.experience) or 0
        director_obj.specialization = request.POST.get('specialization', director_obj.specialization)
        director_obj.portfolio_link = request.POST.get('portfolio_link', director_obj.portfolio_link)

        director_obj.save()

        # ✅ Success message stays for profile page
        messages.success(request, 'Profile updated successfully!')

        # Redirect back to profile page
        return redirect('director:profile')

    # Step 4: render profile page
    return render(request, 'profile.html', {'director': director_obj})


def view_requests(request_obj):
    login_id = request_obj.session.get('login_id')
    if not login_id:
        return redirect('login')

    try:
        director_obj = director.objects.get(login_id_id=login_id)
    except director.DoesNotExist:
        return redirect('login')

    # Fetch all requests for this director's projects
    requests = request.objects.filter(
        project_id__director_id=director_obj
    ).select_related('crew_id', 'project_id').order_by('-requested_at')

    # Status filter
    status_filter = request_obj.GET.get('status')
    if status_filter in ['Pending', 'Approved', 'Rejected']:
        requests = requests.filter(status=status_filter)

    # Project filter
    project_filter = request_obj.GET.get('project')
    if project_filter:
        requests = requests.filter(project_id_id=project_filter)

    # Get director's projects for dropdown
    projects = project.objects.filter(director_id=director_obj)

    return render(request_obj, "director_view_requests.html", {
        "requests": requests,
        "status_filter": status_filter,
        "project_filter": project_filter,
        "projects": projects
    })


def director_view_requests(request):

    status_filter = request.GET.get('status')
    project_filter = request.GET.get('project')

    requests = request.objects.all().order_by('-requested_at')
    projects = project.objects.all()

    if status_filter:
        requests = requests.filter(status=status_filter)

    if project_filter:
        requests = requests.filter(project_id=project_filter)

    return render(request, 'director_view_requests.html', {
        'requests': requests,
        'projects': projects,
        'status_filter': status_filter,
        'project_filter': project_filter
    })


# 🔁 APPROVE / REJECT / BACK TO PENDING

from crewapp.models import request

def update_request_status(req):

    if req.method == "POST":

        req_id = req.POST.get("request_id")
        action = req.POST.get("action")

        try:
            obj = request.objects.get(request_id=req_id)

            if action == "approve":
                obj.status = "Approved"

            elif action == "reject":
                obj.status = "Rejected"

            elif action == "pending":
                obj.status = "Pending"

            obj.save()

        except request.DoesNotExist:
            pass

    return redirect('director:view_requests')



def director_add_review(request):
    login_id = request.session.get('login_id')

    if not login_id:
        return redirect('login')

    # Get all reviews for the current user
    user_reviews = review.objects.filter(reviewer_id=login_id).order_by('-created_at')
    
    # Add like and comment counts to each review dynamically
    for rev in user_reviews:
        # Count likes using the related_name 'likes' from ReviewLike model
        rev.likes_count = rev.likes.count()
        
        # Count top-level comments (not replies) using the related_name 'comments' from ReviewComment model
        rev.comments_count = rev.comments.filter(parent__isnull=True).count()

    if request.method == "POST":
        movie_title = request.POST.get('movie_title')
        release_year = request.POST.get('release_year')
        rating = request.POST.get('rating')
        review_text = request.POST.get('review_text')
        movie_poster = request.FILES.get('movie_poster')

        review.objects.create(
            movie_title=movie_title,
            release_year=release_year,
            rating=rating,
            review_text=review_text,
            movie_poster=movie_poster,
            reviewer_id=login_id
        )

        messages.success(request, "Review Added Successfully 🎬")
        return redirect('director:add_review')

    # Pass user reviews to the template
    context = {
        'reviews': user_reviews
    }
    return render(request, 'director_add_review.html', context)
def edit_review(request, review_id):
    login_id = request.session.get('login_id')
    if not login_id:
        return redirect('login')
    
    review_obj = get_object_or_404(review, review_id=review_id, reviewer_id=login_id)
    
    if request.method == "POST":
        review_obj.movie_title = request.POST.get('movie_title')
        review_obj.release_year = request.POST.get('release_year')
        review_obj.rating = request.POST.get('rating')
        review_obj.review_text = request.POST.get('review_text')
        
        if request.FILES.get('movie_poster'):
            review_obj.movie_poster = request.FILES.get('movie_poster')
        
        review_obj.save()
        messages.success(request, "Review Updated Successfully ✏️")
        return redirect('director:add_review')
    
    return render(request, 'director_edit_review.html', {'review': review_obj})

def delete_review(request, review_id):
    login_id = request.session.get('login_id')
    if not login_id:
        return redirect('login')
    
    if request.method == "POST":
        review_obj = get_object_or_404(review, review_id=review_id, reviewer_id=login_id)
        review_obj.delete()
        messages.success(request, "Review Deleted Successfully 🗑️")
    
    return redirect('director:add_review')

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.contrib import messages
from django.utils import timezone
from .models import project, ProjectChatGroup, ProjectChatMessage
from crewapp.models import request , user
from homeapp.models import director

def start_project_chat(request, project_id):
    """Create or get existing chat group for a project"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)
    
    try:
        # Get the project
        project_obj = get_object_or_404(project, id=project_id)
        
        # Get or create chat group
        chat_group, created = ProjectChatGroup.objects.get_or_create(project=project_obj)
        
        return JsonResponse({
            'success': True,
            'message': 'Chat group ready',
            'chat_url': reverse('director:project_chat_room', args=[project_id]),
            'created': created
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def project_chat_room(request, project_id):
    """Display the chat room for a project"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    # Get the project
    project_obj = get_object_or_404(project, id=project_id)
    
    # Get or create chat group
    chat_group, _ = ProjectChatGroup.objects.get_or_create(project=project_obj)
    
    # Get all messages for this chat
    messages_list = ProjectChatMessage.objects.filter(
        chat_group=chat_group
    ).order_by('created_at')
    
    # Get sender name for current user
    sender_name = "Unknown"
    sender_type = "unknown"
    
    try:
        # Try to get as director
        director_obj = director.objects.get(login_id=login_id)
        sender_name = director_obj.name
        sender_type = "director"
    except director.DoesNotExist:
        try:
            # Try to get as crew
            crew_obj = user.objects.get(login_id=login_id)
            sender_name = crew_obj.name
            sender_type = "crew"
        except user.DoesNotExist:
            pass
    
    context = {
        'project': project_obj,
        'chat_group': chat_group,
        'messages': messages_list,
        'sender_name': sender_name,
        'sender_type': sender_type,
    }
    
    return render(request, 'project_chat_room.html', context)


def send_chat_message(request, project_id):
    """Send a message in the chat room"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)
    
    try:
        # Get message from POST data
        message_text = request.POST.get('message', '').strip()
        
        if not message_text:
            return JsonResponse({'success': False, 'error': 'Message cannot be empty'})
        
        # Get the project and chat group
        project_obj = get_object_or_404(project, id=project_id)
        chat_group = ProjectChatGroup.objects.get(project=project_obj)
        
        # Get sender name
        sender_name = "Unknown"
        sender_type = "unknown"
        
        try:
            director_obj = director.objects.get(login_id=login_id)
            sender_name = director_obj.name
            sender_type = "director"
        except director.DoesNotExist:
            try:
                crew_obj = user.objects.get(login_id=login_id)
                sender_name = crew_obj.name
                sender_type = "crew"
            except user.DoesNotExist:
                pass
        
        # Create message - check if fields exist
        message_data = {
            'chat_group': chat_group,
            'sender_login_id': login_id,
            'message': message_text
        }
        
        # Only add sender_name and sender_type if they exist in the model
        # You can check this by inspecting the model's fields
        message = ProjectChatMessage.objects.create(**message_data)
        
        # If you want to update with sender info after creation (if fields exist)
        try:
            message.sender_name = sender_name
            message.sender_type = sender_type
            message.save(update_fields=['sender_name', 'sender_type'])
        except:
            # Fields don't exist, just continue
            pass
        
        return JsonResponse({
            'success': True,
            'message': {
                'id': message.id,
                'text': message.message,
                'sender_name': sender_name,
                'sender_type': sender_type,
                'created_at': message.created_at.strftime('%I:%M %p'),
                'is_own': True
            }
        })
        
    except ProjectChatGroup.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Chat group not found'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
from django.http import JsonResponse
from crewapp.models import CrewPreviousWork, user

from django.shortcuts import render
from crewapp.models import CrewPreviousWork
from crewapp.models import user   # your crew user model

def crew_previous_works(request, crew_id):

    crew = user.objects.get(id=crew_id)

    works = CrewPreviousWork.objects.filter(crew=crew).order_by('-completed_year')

    context = {
        "crew": crew,
        "works": works
    }

    return render(request, "crew_previous_works.html", context)

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.core.paginator import Paginator
from crewapp.models import review, ReviewLike, ReviewComment, user, login
from homeapp.models import director

# ==================== HELPER FUNCTIONS ====================

def get_user_name(user_id):
    """Get user name from user or director model"""
    try:
        crew = user.objects.get(login_id=user_id)
        return crew.name
    except user.DoesNotExist:
        try:
            dir_obj = director.objects.get(login_id=user_id)
            return dir_obj.name
        except director.DoesNotExist:
            return "User"


def get_user_profile_image(user_id):
    """Get user profile image from user or director model"""
    try:
        crew = user.objects.get(login_id=user_id)
        return crew.profile_image.url if crew.profile_image else None
    except user.DoesNotExist:
        try:
            dir_obj = director.objects.get(login_id=user_id)
            return dir_obj.profile_image.url if dir_obj.profile_image else None
        except director.DoesNotExist:
            return None


# ==================== ALL REVIEWS VIEW ====================

def director_view_all_reviews(request):
    """Fetch and display all reviews except current user's review"""
    
    login_id = request.session.get('login_id')

    # Safe filtering - exclude current user's reviews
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

    return render(request, 'director_all_reviews.html', context)


# ==================== REVIEW DETAIL VIEW ====================

def director_review_detail(request, review_id):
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

    return render(request, 'director_review_detail.html', context)


# ==================== LIKE FUNCTIONALITY ====================

def director_toggle_like(request, review_id):
    """Toggle like/unlike for a review"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return JsonResponse({'success': False, 'error': 'Not authenticated'}, status=401)
    
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)
    
    try:
        review_obj = get_object_or_404(review, review_id=review_id)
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
        
    except review.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Review not found'}, status=404)
    except login.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'User not found'}, status=404)
    except Exception as e:
        # Log the error for debugging
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

# ==================== COMMENT FUNCTIONALITY ====================

def director_add_comment(request, review_id):
    """Add a comment to a review"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to comment')
        return redirect('login')
    
    if request.method == 'POST':
        comment_text = request.POST.get('comment_text', '').strip()
        
        if not comment_text:
            messages.error(request, 'Comment cannot be empty')
            return redirect('director:director_review_detail', review_id=review_id)
        
        try:
            review_obj = get_object_or_404(review, review_id=review_id)
            user_obj = get_object_or_404(login, id=session_login_id)
            
            ReviewComment.objects.create(
                review=review_obj,
                user=user_obj,
                comment_text=comment_text
            )
            
            messages.success(request, 'Comment added successfully')
            return redirect('director:director_review_detail', review_id=review_id)
            
        except Exception as e:
            messages.error(request, f'Error adding comment: {str(e)}')
            return redirect('director:director_review_detail', review_id=review_id)
    
    return redirect('director:director_review_detail', review_id=review_id)


def director_add_comment_reply(request, comment_id):
    """Add a reply to a comment"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to reply')
        return redirect('login')
    
    if request.method == 'POST':
        reply_text = request.POST.get('comment_text', '').strip()
        
        if not reply_text:
            messages.error(request, 'Reply cannot be empty')
            return redirect(request.META.get('HTTP_REFERER', 'director:director_view_all_reviews'))
        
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
            return redirect('director:director_review_detail', review_id=parent_comment.review.review_id)
            
        except Exception as e:
            messages.error(request, f'Error adding reply: {str(e)}')
            if 'parent_comment' in locals():
                return redirect('director:director_review_detail', review_id=parent_comment.review.review_id)
            return redirect('director:director_view_all_reviews')
    
    return redirect(request.META.get('HTTP_REFERER', 'director:director_view_all_reviews'))


def director_delete_comment(request, comment_id):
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
                return redirect('director:director_review_detail', review_id=review_id)
            else:
                messages.error(request, 'You can only delete your own comments')
                return redirect('director:director_review_detail', review_id=comment.review.review_id)
                
        except Exception as e:
            messages.error(request, f'Error deleting comment: {str(e)}')
            return redirect('director:director_view_all_reviews')
    
    return redirect('director:director_view_all_reviews')


def director_edit_comment(request, comment_id):
    """Edit a comment (only by owner)"""
    session_login_id = request.session.get('login_id')
    
    if not session_login_id:
        messages.error(request, 'Please login to edit comments')
        return redirect('login')
    
    if request.method == 'POST':
        comment_text = request.POST.get('comment_text', '').strip()
        
        if not comment_text:
            messages.error(request, 'Comment cannot be empty')
            return redirect(request.META.get('HTTP_REFERER', 'director:director_view_all_reviews'))
        
        try:
            comment = get_object_or_404(
                ReviewComment.objects.select_related('review'), 
                comment_id=comment_id
            )
            
            if comment.user.id == session_login_id:
                comment.comment_text = comment_text
                comment.save()
                messages.success(request, 'Comment updated successfully')
                return redirect('director:director_review_detail', review_id=comment.review.review_id)
            else:
                messages.error(request, 'You can only edit your own comments')
                return redirect('director:director_review_detail', review_id=comment.review.review_id)
                
        except Exception as e:
            messages.error(request, f'Error editing comment: {str(e)}')
            return redirect('director:director_view_all_reviews')
    
    return redirect(request.META.get('HTTP_REFERER', 'director:director_view_all_reviews'))



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from adminapp.models import Complaint
from homeapp.models import login

def director_complaints(request):
    """View all complaints submitted by the logged-in director"""
    login_id = request.session.get('login_id')
    
    if not login_id:
        return redirect('login')
    
    # Get all complaints for this user
    complaints = Complaint.objects.filter(login_id=login_id).order_by('-complaint_date')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    # Filter by type
    type_filter = request.GET.get('type', '')
    if type_filter:
        complaints = complaints.filter(complaint_type=type_filter)
    
    # Count complaints by status for stats
    total_complaints = complaints.count()
    pending_count = complaints.filter(status='pending').count()
    resolved_count = complaints.filter(status='resolved').count()
    in_progress_count = complaints.filter(status='in_progress').count()
    
    context = {
        'complaints': complaints,
        'total_complaints': total_complaints,
        'pending_count': pending_count,
        'resolved_count': resolved_count,
        'in_progress_count': in_progress_count,
        'status_filter': status_filter,
        'type_filter': type_filter,
    }
    
    return render(request, 'complaints.html', context)


def director_add_complaint(request):
    """Add a new complaint and display all complaints for the director"""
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
            return redirect('director:director_add_complaint')
        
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
            return redirect('director:director_add_complaint')  # Redirect back to same page
            
        except Exception as e:
            messages.error(request, f'Error submitting complaint: {str(e)}')
            return redirect('director:director_add_complaint')
    
    # Count complaints by status for stats
    total_complaints = complaints.count()
    pending_count = complaints.filter(status='pending').count()
    resolved_count = complaints.filter(status='resolved').count()
    in_progress_count = complaints.filter(status='in_progress').count()
    
    context = {
        'complaint_types': Complaint.COMPLAINT_TYPES,
        'complaints': complaints,
        'total_complaints': total_complaints,
        'pending_count': pending_count,
        'resolved_count': resolved_count,
        'in_progress_count': in_progress_count,
    }
    
    return render(request, 'add_complaint.html', context)


def director_edit_complaint(request, complaint_id):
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
        return redirect('director:director_complaints')
    
    if request.method == 'POST':
        complaint_type = request.POST.get('complaint_type')
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if not subject or not message:
            messages.error(request, 'Subject and message are required')
            return redirect('director:director_edit_complaint', complaint_id=complaint_id)
        
        try:
            complaint.complaint_type = complaint_type
            complaint.subject = subject
            complaint.message = message
            complaint.save()
            
            messages.success(request, 'Complaint updated successfully!')
            return redirect('director:director_add_complaint')
            
        except Exception as e:
            messages.error(request, f'Error updating complaint: {str(e)}')
            return redirect('director:director_edit_complaint', complaint_id=complaint_id)
    
    context = {
        'complaint': complaint,
        'complaint_types': Complaint.COMPLAINT_TYPES,
    }
    
    return render(request, 'edit_complaint.html', context)


def director_delete_complaint(request, complaint_id):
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
            return redirect('director:director_complaints')
        
        try:
            subject = complaint.subject
            complaint.delete()
            messages.success(request, f'Complaint "{subject}" deleted successfully!')
            
        except Exception as e:
            messages.error(request, f'Error deleting complaint: {str(e)}')
    
    return redirect('director:director_add_complaint')