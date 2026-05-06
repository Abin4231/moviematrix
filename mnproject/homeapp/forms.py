from django import forms
from django.core.exceptions import ValidationError
from .models import login, user

class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
        })
    )
    password = forms.CharField(
        max_length=50,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
        })
    )
class UserRegistrationForm(forms.Form):
    """
    Form for user registration matching your template
    """
    name = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your full name'
        }),
        error_messages={
            'required': 'Full name is required'
        }
    )
    
    email = forms.EmailField(
        max_length=30,
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@example.com'
        }),
        error_messages={
            'required': 'Email is required',
            'invalid': 'Enter a valid email address'
        }
    )
    
    phone = forms.CharField(
        max_length=20,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your phone number'
        }),
        error_messages={
            'required': 'Phone number is required'
        }
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password'
        }),
        required=True,
        error_messages={
            'required': 'Password is required'
        }
    )
    
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter your password'
        }),
        required=True,
        error_messages={
            'required': 'Please confirm your password'
        }
    )
    
    def clean_email(self):
        """Check if email already exists"""
        email = self.cleaned_data.get('email')
        
        # Check if email exists in login table (as username)
        if login.objects.filter(username=email).exists():
            raise ValidationError('This email is already registered')
        
        # Check if email exists in user table
        if user.objects.filter(email=email).exists():
            raise ValidationError('This email is already registered')
        
        return email.lower()  # Store email in lowercase
    
    def clean_password(self):
        """Validate password"""
        password = self.cleaned_data.get('password')
        
        # Check minimum length
        if len(password) < 8:
            raise ValidationError('Password must be at least 8 characters long')
        
        # Check for at least one letter and one number
        has_letter = any(c.isalpha() for c in password)
        has_number = any(c.isdigit() for c in password)
        
        if not has_letter or not has_number:
            raise ValidationError('Password must contain both letters and numbers')
        
        return password
    
    def clean(self):
        """Check if passwords match"""
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')
        
        if password and confirm_password and password != confirm_password:
            raise ValidationError('Passwords do not match')
        
        return cleaned_data
    class LoginForm(forms.Form):
        username = forms.CharField()
        password = forms.CharField(widget=forms.PasswordInput)
from django import forms
from .models import login, director

class DirectorRegistrationForm(forms.Form):
    name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Full Name"
        })
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "Email Address"
        })
    )

    experience = forms.IntegerField(
        min_value=0,
        widget=forms.NumberInput(attrs={
            "class": "form-control",
            "placeholder": "Years of Experience"
        })
    )

    specialization = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Specialization"
        })
    )

    portfolio_link = forms.URLField(
        required=False,
        widget=forms.URLInput(attrs={
            "class": "form-control",
            "placeholder": "Portfolio URL"
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Password"
        })
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Confirm Password"
        })
    )

    # ✅ Validate email uniqueness
    def clean_email(self):
        email = self.cleaned_data.get("email")
        if login.objects.filter(username=email).exists():
            raise forms.ValidationError("Email is already registered")
        return email

    # ✅ Validate password match
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
        return cleaned_data
