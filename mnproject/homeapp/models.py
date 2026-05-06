from django.db import models
from adminapp.models import CrewRole 

class login(models.Model):
    username = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=50)
    role = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.username}"
    
from django.db import models
from adminapp.models import CrewRole
from homeapp.models import login  # assuming your login model is here

class user(models.Model):
    login_id = models.ForeignKey(login, on_delete=models.CASCADE)

    name = models.CharField(max_length=50)
    email = models.EmailField(max_length=50)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=100)

    # ✅ Crew Role from adminapp
    crew_role = models.ForeignKey(
        CrewRole,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    skills = models.CharField(max_length=200, blank=True, default="")
    experience_years = models.IntegerField(default=0)

    profile_image = models.ImageField(
        upload_to='crew_profiles/',
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name

    # ✅ Property to allow templates to access username
    @property
    def username(self):
        return self.login_id.username


class director(models.Model):
    login_id = models.ForeignKey(login, on_delete=models.CASCADE)
    email = models.EmailField(max_length=30, default="")
    name = models.CharField(max_length=30, default="")
    experience = models.IntegerField()
    specialization = models.CharField(max_length=50)
    portfolio_link = models.CharField(max_length=200)

    profile_image = models.ImageField(
        upload_to='director_profiles/',
        null=True,
        blank=True
    )

    status = models.CharField(max_length=20, default="pending")

    def __str__(self):
        return self.name

'''class crew(models.Model):
    crew_id = models.BigIntegerField()
    skills = models.CharField(max_length=75)
    experience_years = models.IntegerField()
    demo_reel = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.skills}"
      '''  