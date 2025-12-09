from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from account.forms import RatingForm
from .models import Job, Profile
from .forms import CustomUserCreationForm, JobForm, ProfileForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
from django.contrib.sites.shortcuts import get_current_site

def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        login(request, user)  # auto-login after activation

        # Choose your redirect:
        return redirect("post_job")  # direct to job posting
        # or: return redirect("welcome")  # go to a welcome dashboard
    else:
        return render(request, "registration/activation_invalid.html")



def resend_activation(request):
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = User.objects.get(email=email, is_active=False)
        except User.DoesNotExist:
            return render(request, "registration/resend.html", {"error": "Email not found or already active."})

        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        domain = get_current_site(request).domain
        activation_link = f"http://{domain}/activate/{uid}/{token}/"

        send_mail(
            "Your activation link",
            f"Click to activate: {activation_link}",
            "yourgmail@gmail.com",
            [user.email],
        )
        return render(request, "registration/confirmation_sent.html", {"email": user.email})
    return render(request, "registration/resend.html")

@login_required
def welcome(request):
    return render(request, "welcome.html")
def job_list(request):
    jobs = Job.objects.all()

    county = request.GET.get("county")
    subcounty = request.GET.get("subcounty")
    category = request.GET.get("category")

    if county:
        jobs = jobs.filter(profile__county__icontains=county)
    if subcounty:
        jobs = jobs.filter(profile__subcounty__icontains=subcounty)
    if category:
        jobs = jobs.filter(profile__category=category)

    return render(request, "job_list.html", {"jobs": jobs})


@login_required
def rate_job(request, job_id):
    job = Job.objects.get(id=job_id)
    if request.method == "POST":
        form = RatingForm(request.POST)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.job = job
            rating.save()
            return redirect("index")
    else:
        form = RatingForm()
    return render(request, "rate_job.html", {"form": form, "job": job})

def profile_detail(request, username):
    user = get_object_or_404(User, username=username)
    profile = getattr(user, "profile", None)
    return render(request, "profile_detail.html", {"user_profile": user, "profile": profile})


@login_required
def edit_profile(request):
    profile = request.user.profile  # thanks to OneToOne relation
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("index")  # back to homepage/dashboard
    else:
        form = ProfileForm(instance=profile)
    return render(request, "edit_profile.html", {"form": form})

@login_required
def post_job(request):
    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user   # link job to the logged-in employer
            job.save()
            return redirect("index")
    else:
        form = JobForm()
    return render(request, "post_job.html", {"form": form})
def index(request):
    query = request.GET.get("q")
    location = request.GET.get("location")
    min_rating = request.GET.get("rating")

    jobs = Job.objects.all()

    if query:
        jobs = jobs.filter(title__icontains=query)

    if location:
        jobs = jobs.filter(location__icontains=location)

    if min_rating:
        jobs = [job for job in jobs if job.average_rating() >= float(min_rating)]

    return render(request, "index.html", {"jobs": jobs})



@login_required
def edit_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    if request.method == "POST":
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect("job_list")
    else:
        form = JobForm(instance=job)
    return render(request, "edit_job.html", {"form": form})

@login_required
def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    if request.method == "POST":
        job.delete()
        return redirect("job_list")
    return render(request, "delete_job.html", {"job": job})



def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # block login until email verified
            user.save()

            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            domain = get_current_site(request).domain  # e.g., localhost:8000
            activation_link = f"http://{domain}/activate/{uid}/{token}/"

            send_mail(
                "Activate your BlackColor Jobs account",
                f"Hello {user.username},\n\nClick to activate your account:\n{activation_link}\n\nIf you didn't register, ignore this email.",
                "yourgmail@gmail.com",
                [user.email],
                fail_silently=False,
            )
            return render(request, "confirmation_sent.html", {"email": user.email})
    else:
        form = CustomUserCreationForm()
    return render(request, "register.html", {"form": form})



def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("index")
    else:
        form = AuthenticationForm()
    return render(request, "login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect("index")
