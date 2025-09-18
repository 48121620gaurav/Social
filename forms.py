from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from django.contrib.auth.models import User
from django import forms
from django.contrib.auth import get_user_model

from .models import Post

# Login Form
class LoginForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)

# Signup Form
class SignupForm(UserCreationForm):
    class Meta:
        model = CustomUser  # If you're using a custom user model
        fields = ['first_name', 'last_name', 'email', 'username', 'age', 'password1', 'password2']

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['image', 'caption']

User = get_user_model()

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User

        fields = ['username', 'email', 'bio', 'profile_image']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'input-field'}),
            'email': forms.EmailInput(attrs={'class': 'input-field'}),
            'bio': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
        }


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'age', 'profile_image']  # Match model field names

