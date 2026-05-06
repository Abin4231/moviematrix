from django.db import models
from homeapp.models import user
from director.models import project
from homeapp.models import login
# Create your models here.
class request(models.Model):

    request_id = models.BigAutoField(primary_key=True)

    project_id = models.ForeignKey(
        project,
        on_delete=models.CASCADE
    )

    crew_id = models.ForeignKey(
        user,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    requested_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.crew_id.name} requested for {self.project_id.title}"


class CrewPreviousWork(models.Model):

    work_id = models.AutoField(primary_key=True)

    crew = models.ForeignKey(
        user,
        on_delete=models.CASCADE
    )

    work_title = models.CharField(max_length=200)

    role_done = models.CharField(max_length=100)

    description = models.TextField()

    work_image = models.ImageField(
        upload_to='crew_works/',
        null=True,
        blank=True
    )

    completed_year = models.IntegerField()

    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.crew.name} - {self.work_title}"
    
class review(models.Model):

    review_id = models.AutoField(primary_key=True)

    movie_title = models.CharField(max_length=200)

    release_year = models.IntegerField()

    movie_poster = models.ImageField(
        upload_to='movie_posters/',
        null=True,
        blank=True
    )

    reviewer = models.ForeignKey(
        login,
        on_delete=models.CASCADE
    )

    rating = models.PositiveIntegerField(
        choices=[(i, i) for i in range(1, 6)]
    )

    review_text = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.movie_title} - {self.reviewer.email} ({self.rating}/5)"
    
from django.db import models
from .models import review, login  # Import your existing models

class ReviewLike(models.Model):
    """
    Model for tracking likes on reviews
    Ensures one like per user per review
    """
    like_id = models.AutoField(primary_key=True)
    
    review = models.ForeignKey(
        review,
        on_delete=models.CASCADE,
        related_name="likes"
    )
    
    user = models.ForeignKey(
        login,
        on_delete=models.CASCADE,
        related_name="review_likes"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['review', 'user']  # Prevents multiple likes from same user
        ordering = ['-created_at']
        verbose_name = "Review Like"
        verbose_name_plural = "Review Likes"
    
    def __str__(self):
        return f"{self.user.username} liked review {self.review.review_id}"


class ReviewComment(models.Model):
    """
    Model for comments on reviews with reply functionality
    Uses self-referential foreign key for nested comments (replies)
    """
    comment_id = models.AutoField(primary_key=True)
    
    review = models.ForeignKey(
        review,
        on_delete=models.CASCADE,
        related_name="comments"
    )
    
    user = models.ForeignKey(
        login,
        on_delete=models.CASCADE,
        related_name="review_comments"
    )
    
    comment_text = models.TextField()
    
    # Self-referential foreign key for replies
    parent = models.ForeignKey(
        'self',  # References the same model
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']  # Newest first
        verbose_name = "Review Comment"
        verbose_name_plural = "Review Comments"
    
    def __str__(self):
        if self.parent:
            return f"Reply by {self.user.username} to comment {self.parent.comment_id}"
        return f"Comment by {self.user.username} on review {self.review.review_id}"
    
    @property
    def is_reply(self):
        """Check if this is a reply to another comment"""
        return self.parent is not None
    
    @property
    def reply_count(self):
        """Get number of replies to this comment"""
        return self.replies.count()