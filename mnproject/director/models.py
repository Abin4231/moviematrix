from django.db import models
from homeapp.models import director
from adminapp.models import CrewRole 

class project(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('active', 'Active'),
    )

    director_id = models.ForeignKey(director, on_delete=models.CASCADE)

    title = models.CharField(max_length=100, default="")
    genre = models.CharField(max_length=50, default="")
    description = models.TextField(default="")

    project_image = models.ImageField(
        upload_to='project_images/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'   # 🔥 IMPORTANT
    )

    def __str__(self):
        return self.title

class ProjectRequirements(models.Model):
    project_id = models.ForeignKey('project', on_delete=models.CASCADE)  # project_id FK
    role_required = models.CharField(max_length=100)                 # Role needed, e.g., Cinematographer
    count_required = models.PositiveIntegerField(default=1)          # Number of people needed for the role
    status = models.CharField(max_length=20, default="active")
    def __str__(self):
        return f"{self.role_required} for {self.project.title}"

class ProjectChatGroup(models.Model):

    project = models.OneToOneField(
        project,
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Chat Group - {self.project.title}"

class ProjectChatMessage(models.Model):
    chat_group = models.ForeignKey(
        ProjectChatGroup,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    sender_login_id = models.IntegerField()
    sender_name = models.CharField(max_length=255, blank=True, null=True)  # Add this
    sender_type = models.CharField(max_length=20, blank=True, null=True)    # Add this
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender_name or self.sender_login_id}"