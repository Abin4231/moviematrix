from django.shortcuts import render
from homeapp.models import director
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import CrewRole
from django.shortcuts import render, redirect
from director.models import project, ProjectRequirements

# def index(request):
#     return render(request, 'index.html')

def admindashboard(request):
    return render(request, 'admin_dashboard.html')

def manage_directors(request):
    directors = director.objects.all().order_by('-id')
    return render(request, 'manage_directors.html', {'directors': directors})

def approve_director(request, id):
    if request.method == "POST":
        dir_obj = get_object_or_404(director, id=id)
        dir_obj.status = "approved"
        dir_obj.save()

    return redirect("/admin_dashboard/manage-directors/?approved=1")

def move_to_pending(request, id):
    if request.method == "POST":
        dir_obj = get_object_or_404(director, id=id)
        dir_obj.status = "pending"
        dir_obj.save()

    # Redirect with a query parameter to show success
    return redirect("/admin_dashboard/manage-directors/?moved=1")
def add_crew_role(request):
    if request.method == "POST":
        role_name = request.POST.get("role_name")
        description = request.POST.get("description", "")

        if not role_name:
            messages.error(request, "Role name is required!")
        else:
            # Check if role already exists
            if CrewRole.objects.filter(role_name__iexact=role_name).exists():
                messages.error(request, "This role already exists!")
            else:
                CrewRole.objects.create(role_name=role_name, description=description)
                messages.success(request, f"Crew role '{role_name}' added successfully!")
                return redirect('adminapp:add_crew_role')

    return render(request, "adminapp/addrole.html")
def add_crew_role(request):
    if request.method == "POST":
        role_id = request.POST.get("role_id")  # hidden field for edit
        role_name = request.POST.get("role_name")
        description = request.POST.get("description", "")

        if not role_name:
            messages.error(request, "Role name is required!")
        else:
            # EDIT CASE
            if role_id:
                try:
                    role = CrewRole.objects.get(id=role_id)
                    # check duplicate name excluding this role
                    if CrewRole.objects.filter(role_name__iexact=role_name).exclude(id=role_id).exists():
                        messages.error(request, "This role name already exists!")
                    else:
                        role.role_name = role_name
                        role.description = description
                        role.save()
                        messages.success(request, f"Crew role '{role_name}' updated successfully!")
                        return redirect('adminapp:add_crew_role')
                except CrewRole.DoesNotExist:
                    messages.error(request, "Role not found!")

            # NEW ADDITION
            else:
                if CrewRole.objects.filter(role_name__iexact=role_name).exists():
                    messages.error(request, "This role already exists!")
                else:
                    CrewRole.objects.create(role_name=role_name, description=description)
                    messages.success(request, f"Crew role '{role_name}' added successfully!")
                    return redirect('adminapp:add_crew_role')

    # fetch all roles to display
    crew_roles = CrewRole.objects.all()
    return render(request, "addrole.html", {"crew_roles": crew_roles})

def delete_crew_role(request, role_id):
    role = get_object_or_404(CrewRole, id=role_id)
    role_name = role.role_name
    role.delete()
    messages.success(request, f"Crew role '{role_name}' deleted successfully!")
    return redirect('adminapp:add_crew_role')

from django.contrib.auth import logout

def admin_logout(request):
    logout(request)  # Logs out the current user
    return redirect('home') 


def admin_view_projects(request):

    status_filter = request.GET.get('status', '').strip()

    projects = project.objects.select_related('director_id').order_by('-created_at')

    # ✅ Apply filter ONLY if valid
    if status_filter in ['pending', 'active']:
        projects = projects.filter(status=status_filter)

    context = {
        'projects': projects,
        'status_filter': status_filter
    }

    return render(request, 'admin_view_projects.html', context)

def update_project_status(request):

    if request.method == "POST":

        project_id = request.POST.get('project_id')
        action = request.POST.get('action')

        proj = get_object_or_404(project, id=project_id)

        # ✅ Update project status
        if action == "approve":
            proj.status = "active"

        elif action == "pending":
            proj.status = "pending"

        proj.save()

        # ✅ Update related requirements SAFELY (if exist)
        ProjectRequirements.objects.filter(project_id=proj).update(status=proj.status)

    return redirect('adminapp:admin_view_projects')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from .models import Complaint
from homeapp.models import director,user


def get_user_name(login_obj):
    """Helper function to get user name from login object"""
    try:
        # Try to get from crew
        crew = user.objects.get(login_id=login_obj)
        return crew.name
    except user.DoesNotExist:
        try:
            # Try to get from director
            dir_obj = director.objects.get(login_id=login_obj)
            return dir_obj.name
        except director.DoesNotExist:
            return "Unknown User"

def admin_complaints(request):
    """View all complaints in table format (admin side)"""
    admin_id = request.session.get('login_id')
    
    if not admin_id:
        return redirect('login')
    
    # Get all complaints
    complaints = Complaint.objects.all().order_by('-complaint_date')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    # Filter by type
    type_filter = request.GET.get('type', '')
    if type_filter:
        complaints = complaints.filter(complaint_type=type_filter)
    
    # Get user names for each complaint
    for complaint in complaints:
        complaint.user_name = get_user_name(complaint.login_id)
    
    # Statistics
    total_complaints = Complaint.objects.count()
    pending_count = Complaint.objects.filter(status='pending').count()
    in_progress_count = Complaint.objects.filter(status='in_progress').count()
    resolved_count = Complaint.objects.filter(status='resolved').count()
    
    context = {
        'complaints': complaints,
        'total_complaints': total_complaints,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'resolved_count': resolved_count,
        'status_filter': status_filter,
        'type_filter': type_filter,
    }
    
    return render(request, 'complaints.html', context)


def admin_reply_complaint(request, complaint_id):
    """Reply to a complaint"""
    admin_id = request.session.get('login_id')
    
    if not admin_id:
        return redirect('login')
    
    if request.method == 'POST':
        reply_text = request.POST.get('reply_text', '').strip()
        status = request.POST.get('status', 'in_progress')
        
        if not reply_text:
            messages.error(request, 'Reply cannot be empty')
            return redirect('adminapp:admin_complaints')
        
        try:
            complaint = get_object_or_404(Complaint, complaint_id=complaint_id)
            complaint.reply = reply_text
            complaint.reply_date = timezone.now()
            complaint.status = status
            complaint.save()
            
            messages.success(request, f'Reply sent to {get_user_name(complaint.login_id)} successfully!')
            
        except Exception as e:
            messages.error(request, f'Error sending reply: {str(e)}')
    
    return redirect('adminapp:admin_complaints')
def send_reply(request, id):
    complaint = Complaint.objects.get(id=id)

    if request.method == "POST":
        new_reply = request.POST.get('reply')

        # replace old reply completely
        complaint.reply = new_reply
        complaint.save()

    return redirect('admin_view_complaints')

from django.db.models import Count
from homeapp.models import director, user
from director.models import project
from .models import Complaint, CrewRole


from django.shortcuts import render
from django.db.models import Count
from homeapp.models import director, user
from director.models import project
from .models import Complaint


def admin_report(request):

    # 🎬 Directors
    total_directors = director.objects.count()
    approved_directors = director.objects.filter(status="approved").count()
    pending_directors = director.objects.filter(status="pending").count()

    # 🎥 Projects
    total_projects = project.objects.count()
    approved_projects = project.objects.filter(status="active").count()
    pending_projects = project.objects.filter(status="pending").count()

    # 👥 Crew by Role
    crew_by_role = (
        user.objects
        .values('crew_role__role_name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    # 🧾 Complaints (FULL FIX)
    total_complaints = Complaint.objects.count()
    pending_complaints = Complaint.objects.filter(status="pending").count()
    in_progress_complaints = Complaint.objects.filter(status="in_progress").count()
    resolved_complaints = Complaint.objects.filter(status="resolved").count()

    context = {
        "total_directors": total_directors,
        "approved_directors": approved_directors,
        "pending_directors": pending_directors,

        "total_projects": total_projects,
        "approved_projects": approved_projects,
        "pending_projects": pending_projects,

        "crew_by_role": crew_by_role,

        "total_complaints": total_complaints,
        "pending_complaints": pending_complaints,
        "in_progress_complaints": in_progress_complaints,
        "resolved_complaints": resolved_complaints,
    }

    return render(request, "generatereport.html", context)


