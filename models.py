# from django import forms
# from django.contrib.auth.forms import UserCreationForm
# from .models import CustomUser
# from django.contrib.auth.models import User
# from django import forms
# from django.contrib.auth import get_user_model

# from .models import Post

# # Login Form
# class LoginForm(forms.Form):
#     username = forms.CharField(max_length=100)
#     password = forms.CharField(widget=forms.PasswordInput)

# # Signup Form
# class SignupForm(UserCreationForm):
#     class Meta:
#         model = CustomUser  # If you're using a custom user model
#         fields = ['first_name', 'last_name', 'email', 'username', 'age', 'password1', 'password2']

# class PostForm(forms.ModelForm):
#     class Meta:
#         model = Post
#         fields = ['image', 'caption']

# User = get_user_model()

# class ProfileForm(forms.ModelForm):
#     class Meta:
#         model = User

#         fields = ['username', 'email', 'bio', 'profile_image']
#         widgets = {
#             'username': forms.TextInput(attrs={'class': 'input-field'}),
#             'email': forms.EmailInput(attrs={'class': 'input-field'}),
#             'bio': forms.Textarea(attrs={'class': 'input-field', 'rows': 3}),
#         }


# class EditProfileForm(forms.ModelForm):
#     class Meta:
#         model = CustomUser
#         fields = ['first_name', 'last_name', 'email', 'age', 'profile_image']  # Match model field names


from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
import os

# ✅ Custom validator for image extensions
def validate_image_extension(value):
    ext = os.path.splitext(value.name)[1]  # Get file extension
    valid_extensions = ['.jpg', '.jpeg', '.png']
    if not ext.lower() in valid_extensions:
        raise ValidationError('Unsupported file extension. Only .jpg, .jpeg, and .png are allowed.')

class CustomUser(AbstractUser):
    age = models.IntegerField(null=True, blank=True)
    bio = models.TextField(null=True, blank=True)  # Allow NULL values, No signup errors!
    profile_image = models.ImageField(
        upload_to='profile_images/',
        blank=True,
        null=True,
        validators=[validate_image_extension]  # ✅ Added validation here if used in future
    )
    following = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='followers')

    def __str__(self):
        return self.username

class Post(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # Cascade delete when user is deleted
    image = models.ImageField(upload_to='posts/')
    caption = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    following = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='followers',
        blank=True
    )

    def __str__(self):
        return f"Post by {self.user.username} on {self.created_at}"

# ✅ FaceData model to store face scan image of the user
class FaceData(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)  # Cascade delete when user is deleted
    image = models.ImageField(upload_to='faces/')

    def __str__(self):
        return f"FaceData for {self.user.username}"

class Message(models.Model):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="sent_messages")
    receiver = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="received_messages")
    text = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    seen = models.BooleanField(default=False)  # Track if message is read or not


    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username}: {self.text}"
