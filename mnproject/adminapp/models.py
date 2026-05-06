from django.db import models

class CrewRole(models.Model):
    role_name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.role_name

from django.db import models

class Complaint(models.Model):

    complaint_id = models.AutoField(primary_key=True)

    login_id = models.ForeignKey(
        'homeapp.login',
        on_delete=models.CASCADE
    )

    COMPLAINT_TYPES = [
        ('complaint', 'Complaint'),
        ('suggestion', 'Suggestion'),
        ('bug', 'Bug Report'),
        ('feature', 'Feature Request'),
        ('feedback', 'Feedback'),
    ]

    complaint_type = models.CharField(
        max_length=20,
        choices=COMPLAINT_TYPES,
        default='complaint'
    )

    subject = models.CharField(max_length=200)
    message = models.TextField()

    complaint_date = models.DateTimeField(auto_now_add=True)

    reply = models.TextField(blank=True, null=True)
    reply_date = models.DateTimeField(blank=True, null=True)

    status = models.CharField(max_length=20, default="pending")

    def __str__(self):
        return self.subject