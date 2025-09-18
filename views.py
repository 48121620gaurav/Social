# accounts/views.py
from django.shortcuts import render, redirect
from .forms import SignupForm, LoginForm
from django.contrib.auth import authenticate, login
from django.contrib import messages
import base64
import face_recognition
from django.core.files.base import ContentFile
from django.shortcuts import render, redirect
from .forms import SignupForm
from .models import CustomUser, FaceData  # Make sure FaceData model exists
from django.contrib import messages
from .forms import PostForm
from .models import Post

from .models import Post, CustomUser  # ya jo bhi user model hai
from .forms import EditProfileForm
from django.shortcuts import render, redirect

from django.contrib.auth.decorators import login_required
from .forms import PostForm
from .forms import SignupForm
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, get_object_or_404
from .models import models
from django.db.models import Q

from accounts.models import Message
# Sign Up View

import json
from django.http import JsonResponse
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from accounts.models import Message
CustomUser = get_user_model()
from django.contrib.auth.decorators import login_required

import base64
from django.shortcuts import render, redirect
from django.core.files.base import ContentFile
from django.contrib import messages
import face_recognition
from .forms import SignupForm
from .models import FaceData

def login_view(request):
    if request.method == "POST":
        # Authentication code yahan dalna
        return redirect('accounts/dashboard/')
    return render(request, 'accounts/login.html')

# def signup_view(request):
#     if request.method == 'POST':
#         form = SignupForm(request.POST)
#         face_b64 = request.POST.get('face_image')

#         if not face_b64:
#             return render(request,'accounts/signup.html',{
#                 'form': form,
#                 'error': 'Please complete the liveness check first.'
#             })

#         # decode & save uploaded face
#         fmt, imgstr = face_b64.split(';base64,')
#         img_data = base64.b64decode(imgstr)
#         face_file = ContentFile(img_data, name='face.jpg')

#         # load & detect faces
#         img = face_recognition.load_image_file(face_file)
#         locs = face_recognition.face_locations(img)
#         if len(locs) != 1:
#             return render(request,'accounts/signup.html',{
#                 'form': form,
#                 'error': 'Exactly one real human face is required.'
#             })

#         enc = face_recognition.face_encodings(img)[0]
#         # uniqueness check
#         for rec in FaceData.objects.all():
#             known = face_recognition.face_encodings(
#                 face_recognition.load_image_file(rec.image.path)
#             )[0]
#             if face_recognition.compare_faces([known], enc)[0]:
#                 return render(request,'accounts/signup.html',{
#                     'form': form,
#                     'error': 'This face is already registered.'
#                 })

#         if form.is_valid():
#             user = form.save()
#             FaceData.objects.create(user=user, image=face_file)
#             messages.success(request,'Signup successful! Please log in.')
#             return redirect('login')
#         else:
#             messages.error(request,'Signup failed—please correct the errors.')
#     else:
#         form = SignupForm()

#     return render(request,'accounts/signup.html', {'form': form})
import base64
import uuid
import os
from django.conf import settings
from django.core.files import File
from django.shortcuts import render, redirect
from django.contrib import messages
import face_recognition
from .forms import SignupForm
from .models import FaceData

def signup_view(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        face_b64 = request.POST.get('face_image')

        if not face_b64:
            return render(request, 'accounts/signup.html', {
                'form': form,
                'error': 'Please complete the liveness check first.'
            })

        if not face_b64.startswith("data:image"):
            return render(request, 'accounts/signup.html', {
                'form': form,
                'error': 'Invalid image format received.'
            })

        try:
            # Step 1: Decode base64 image and save to disk
            fmt, imgstr = face_b64.split(';base64,')
            img_data = base64.b64decode(imgstr)

            filename = f"{uuid.uuid4().hex}.jpg"
            folder = os.path.join(settings.MEDIA_ROOT, "faces")
            os.makedirs(folder, exist_ok=True)
            file_path = os.path.join(folder, filename)

            with open(file_path, "wb") as f:
                f.write(img_data)

            # Step 2: Load image and detect face
            img = face_recognition.load_image_file(file_path)
            locs = face_recognition.face_locations(img)

            if len(locs) != 1:
                return render(request, 'accounts/signup.html', {
                    'form': form,
                    'error': 'Exactly one real human face is required.'
                })

            encodings = face_recognition.face_encodings(img)
            if not encodings:
                return render(request, 'accounts/signup.html', {
                    'form': form,
                    'error': 'Could not encode face. Please try again.'
                })
            enc = encodings[0]

            # Step 3: Check for duplicate face
            for rec in FaceData.objects.all():
                try:
                    known_img = face_recognition.load_image_file(rec.image.path)
                    known_enc = face_recognition.face_encodings(known_img)
                    if known_enc and face_recognition.compare_faces([known_enc[0]], enc)[0]:
                        return render(request, 'accounts/signup.html', {
                            'form': form,
                            'error': 'This face is already registered.'
                        })
                except Exception as e:
                    print(f"⚠️ Error comparing face: {e}")
                    continue

            # Step 4: Save user and face image
            if form.is_valid():
                user = form.save()
                # Save to ImageField properly
                FaceData.objects.create(user=user, image=f"faces/{filename}")
                messages.success(request, 'Signup successful! Please log in.')
                return redirect('login')
            else:
                messages.error(request, 'Signup failed—please correct the errors.')

        except Exception as e:
            print(f"⚠️ Signup error: {e}")
            return render(request, 'accounts/signup.html', {
                'form': form,
                'error': 'Something went wrong while processing your face image.'
            })

    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')  # After login, redirect to dashboard
            else:
                return redirect('login')  # If authentication fails, redirect to login page
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})
# Dashboard View
def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')
# Logout View
def logout_view(request):
    # logout(request)
    return redirect('login')
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user  # Associate the post with the logged-in user
            post.save()  # Save the post to the database
            return redirect('profile')  # Redirect to profile page after post creation
    else:
        form = PostForm()
    return render(request, 'accounts/create_post.html', {'form': form})

def home_feed(request):
    posts = Post.objects.all().order_by('-created_at')
    return render(request, 'accounts/home_feed.html', {'posts': posts})  # Ensure template path is correct

def profile(request):
    posts = Post.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/profile.html', {'posts': posts})

@csrf_exempt
def create_post(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        caption = request.POST.get('caption')
        user = request.user

        if not image:
            return JsonResponse({'error': 'No image found'}, status=400)

        post = Post.objects.create(user=user, image=image, caption=caption)
        return JsonResponse({'message': 'Post uploaded successfully'}, status=200)

# def search_page(request):
#     return render(request, 'accounts/search.html')

def search_results(request):
    q = request.GET.get('q','').strip()
    results = CustomUser.objects.filter(
        Q(username__icontains=q) |
        Q(first_name__icontains=q)
    ) if q else []
    return render(request, 'accounts/search_results.html', {
        'results': results,
        'query': q
    })
@login_required
def search_page(request):
    # Renders the blank search form
    return render(request, 'accounts/search.html')
@login_required
def search_page(request):
    return render(request, 'accounts/search.html')

@login_required
def profile(request):
    """View for current user's own profile"""
    return view_profile(request, request.user.username)

@login_required
def view_profile(request, username):
    """View for any user's profile"""
    user_profile = get_object_or_404(CustomUser, username=username)
    posts = Post.objects.filter(user=user_profile)
    followers_count = user_profile.followers.count()
    following_count = user_profile.following.count()
    is_own = (request.user == user_profile)

    is_following = False
    if request.user.is_authenticated and not is_own:
        is_following = request.user.following.filter(pk=user_profile.pk).exists()

    context = {
        'user_profile': user_profile,
        'posts': posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'is_own': is_own,
        'is_following': is_following,
    }
    return render(request, 'accounts/user_profile.html', context)

@login_required
def follow_user(request, username):
    target = get_object_or_404(CustomUser, username=username)
    if target != request.user:
        request.user.following.add(target)
    return redirect('view_profile', username=username)

@login_required
def unfollow_user(request, username):
    target = get_object_or_404(CustomUser, username=username)
    request.user.following.remove(target)
    return redirect('view_profile', username=username)


@login_required
def edit_profile(request):  # Renamed to be more consistent
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('my_profile')  # Make sure 'profile' matches your URL name
    else:
        form = EditProfileForm(instance=request.user)

    return render(request, 'accounts/edit_profile.html', {'form': form})



from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Message, CustomUser
from django.db.models import Q
import json

# Endpoint to search users
def search_users(request):
    query = request.GET.get("q", "").strip()
    users = CustomUser.objects.filter(username__icontains=query)[:5]

    data = [{"username": user.username} for user in users]
    return JsonResponse({"users": data})

# Check if the user has new messages
@login_required
def check_new_messages(request):
    new_messages = Message.objects.filter(receiver=request.user, seen=False).exists()
    return JsonResponse({"has_new_messages": new_messages})

# Mark message as read
@login_required
def mark_message_as_read(request):
    try:
        sender_username = request.GET.get("sender", "").strip()
        if not sender_username:
            return JsonResponse({"error": "Sender username is required"}, status=400)

        sender = get_object_or_404(CustomUser, username=sender_username)
        Message.objects.filter(sender=sender, receiver=request.user, seen=False).update(seen=True)

        return JsonResponse({"status": "success"})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

# Message page view
@login_required
def message_page(request):
    return render(request, "accounts/message.html")

# Chat view for messages between users
@login_required
def chat_view(request, username):
    user_profile = get_object_or_404(CustomUser, username=username)
    messages = Message.objects.filter(
        Q(sender=request.user, receiver=user_profile) |
        Q(sender=user_profile, receiver=request.user)
    ).order_by("timestamp")
    return render(request, "accounts/chat.html", {
        "user_profile": user_profile,
        "messages": messages
    })

@login_required
def message_search(request):
    q = request.GET.get("q", "").strip()
    results = CustomUser.objects.filter(
        Q(username__icontains=q) | Q(first_name__icontains=q)
    ) if q else []
    return render(request, "accounts/message.html", {"results": results, "query": q})

def get_messages(request):
    username = request.GET.get('username')
    try:
        receiver = CustomUser.objects.get(username=username)
        messages = Message.objects.filter(receiver=receiver).order_by('-timestamp')
        message_data = [{'sender': msg.sender.username, 'text': msg.text} for msg in messages]
        return JsonResponse({'messages': message_data})
    except CustomUser.DoesNotExist:
        return JsonResponse({'error': 'Receiver not found!'}, status=404)

@csrf_exempt
def send_message(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        text = data.get('text')
        sender = request.user  # Get logged-in user
        try:
            receiver = CustomUser.objects.get(username=username)
            message = Message.objects.create(sender=sender, receiver=receiver, text=text)
            message.save()
            return JsonResponse({'status': 'Message sent successfully!'})
        except CustomUser.DoesNotExist:
            return JsonResponse({'error': 'Receiver not found!'}, status=404)
    return JsonResponse({'status': 'Failed to send message!'}, status=400)

# Mark a message as read
def mark_as_read(request, message_id):
    try:
        message = Message.objects.get(id=message_id)
        message.seen = True  # Mark the message as read
        message.save()
    except Message.DoesNotExist:
        return JsonResponse({'error': 'Message not found!'}, status=404)
    return redirect('inbox')
@login_required
def toggle_follow(request, username):
    user_to_follow = get_object_or_404(CustomUser, username=username)
    current_user = request.user

    if user_to_follow in current_user.following.all():
        current_user.following.remove(user_to_follow)  # Unfollow action
        following_status = "Follow"
    else:
        current_user.following.add(user_to_follow)  # Follow action
        following_status = "Following"

    return JsonResponse({"status": following_status})
def more_view(request):
    return render(request, 'accounts/more.html')
def get_messages(request):
    username = request.GET.get("username")
    if not username:
        return JsonResponse({"error": "Username required"}, status=400)

    try:
        user = request.user
        receiver = CustomUser.objects.get(username=username)

        messages = Message.objects.filter(sender=user, receiver=receiver) | Message.objects.filter(sender=receiver, receiver=user)
        messages = messages.order_by("timestamp")

        message_data = [{"sender": msg.sender.username, "text": msg.text} for msg in messages]
        return JsonResponse({"messages": message_data})

    except CustomUser.DoesNotExist:
        return JsonResponse({"error": "User not found"}, status=404)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
def check_unread_messages(request):
    user = request.user
    unread_count = Message.objects.filter(receiver=user, seen=False).count()
    return JsonResponse({"unread_count": unread_count})
def latest_unread_sender(request):
    user = request.user
    latest_message = Message.objects.filter(receiver=user, seen=False).order_by("-timestamp").first()

    if latest_message:
        return JsonResponse({"sender": latest_message.sender.username})
    return JsonResponse({"sender": None})
