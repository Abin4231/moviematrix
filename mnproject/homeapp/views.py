from django.shortcuts import render, redirect
from django.contrib import messages
from .models import login, user, director
from django.db import IntegrityError
from django.contrib.auth import authenticate
import re
from django.contrib.auth import authenticate, login as auth_login
from .models import login as LoginModel, director
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import login as LoginModel, director


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = LoginModel.objects.get(username=username, password=password)
        except LoginModel.DoesNotExist:
            messages.error(request, "Invalid username or password")
            return render(request, "login.html")

        role = user.role.lower()

        # ✅ ADMIN
        if role == "admin":
            request.session['login_id'] = user.id
            request.session['role'] = role
            return redirect("adminapp:admindashboard")

        # ✅ CREW  (THIS WAS MISSING)
        elif role == "crew":
            request.session['login_id'] = user.id   # 🔥 REQUIRED
            request.session['role'] = role
            return redirect("crewapp:dashboard")

        # ✅ DIRECTOR
        elif role == "director":
            request.session['login_id'] = user.id
            request.session['role'] = role

            try:
                director_obj = director.objects.get(login_id=user)
                if director_obj.status.lower() == "approved":
                    return redirect("director:dashboard")
                else:
                    messages.warning(request, "Your director account is pending approval")
            except director.DoesNotExist:
                messages.error(request, "Director profile not found")

        return render(request, "login.html")

    return render(request, "login.html")

def index(request):
    return render(request, 'index.html')

import re
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

def user_registration(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        context = {
            "name": name,
            "email": email,
            "phone": phone,
        }

        # Name validation (should not contain numbers)
        if not name.replace(" ", "").isalpha():
            messages.error(request, "Name should contain only letters")
            return render(request, "user_registration.html", context)

        # Phone validation (only digits and exactly 10 digits)
        if not phone.isdigit():
            messages.error(request, "Phone number must contain only digits")
            return render(request, "user_registration.html", context)

        if len(phone) != 10:
            messages.error(request, "Phone number must be exactly 10 digits")
            return render(request, "user_registration.html", context)

        # Email validation
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Enter a valid email address")
            return render(request, "user_registration.html", context)

        # Password match check
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "user_registration.html", context)

        # Password strength check
        if len(password) < 8 or not re.search("[A-Za-z]", password) or not re.search("[0-9]", password):
            messages.error(request, "Password must contain letters and numbers and be at least 8 characters long")
            return render(request, "user_registration.html", context)

        # Check if email already exists
        if user.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return render(request, "user_registration.html", context)

        try:
            login_obj = login.objects.create(
                username=email,
                password=password,  # ⚠ consider hashing later
                role="crew"
            )

            user.objects.create(
                login_id=login_obj,
                name=name,
                email=email,
                phone=phone,
                address=""
            )

            messages.success(request, "Account created successfully. Please login.")
            return redirect("login")

        except IntegrityError:
            messages.error(request, "Something went wrong. Please try again.")
            return render(request, "user_registration.html", context)

    return render(request, "user_registration.html")

  
  
import re
from django.core.exceptions import ValidationError
from django.core.validators import validate_email, URLValidator

def director_registration(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        experience = request.POST.get("experience")
        specialization = request.POST.get("specialization")
        portfolio_link = request.POST.get("portfolio_link")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        context = {
            "name": name,
            "email": email,
            "experience": experience,
            "specialization": specialization,
            "portfolio_link": portfolio_link,
        }

        # ✅ Name validation (only letters)
        if not name.replace(" ", "").isalpha():
            messages.error(request, "Name should contain only letters")
            return render(request, "director_registration.html", context)

        # ✅ Email validation
        try:
            validate_email(email)
        except ValidationError:
            messages.error(request, "Enter a valid email address")
            return render(request, "director_registration.html", context)

        # ✅ Experience validation (must be number, positive)
        if not experience.isdigit() or int(experience) < 0:
            messages.error(request, "Experience must be a valid positive number")
            return render(request, "director_registration.html", context)

        # ✅ Portfolio link validation (if provided)
        if portfolio_link:
            validator = URLValidator()
            try:
                validator(portfolio_link)
            except ValidationError:
                messages.error(request, "Enter a valid portfolio URL")
                return render(request, "director_registration.html", context)

        # ✅ Password match
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "director_registration.html", context)

        # ✅ Password strength
        if len(password) < 8 or not re.search("[A-Za-z]", password) or not re.search("[0-9]", password):
            messages.error(request, "Password must contain letters and numbers and be at least 8 characters long")
            return render(request, "director_registration.html", context)

        # ✅ Check email already exists
        if LoginModel.objects.filter(username=email).exists():
            messages.error(request, "Email already registered")
            return render(request, "director_registration.html", context)

        try:
            # Create login record
            login_obj = LoginModel.objects.create(
                username=email,
                password=password,  # ⚠ should hash in real apps
                role="director"
            )

            # Create director record
            director.objects.create(
                login_id=login_obj,
                email=email,
                name=name,
                experience=experience,
                specialization=specialization,
                portfolio_link=portfolio_link,
                status="pending"
            )

            messages.success(
                request,
                "Director application submitted successfully. Please wait for admin approval."
            )
            return redirect("login")

        except Exception:
            messages.error(request, "Something went wrong. Please try again.")
            return render(request, "director_registration.html", context)

    return render(request, "director_registration.html")
from django.shortcuts import redirect

def logout_view(request):
    request.session.flush()   # clears all session data
    return redirect('login')  # redirect to login page    