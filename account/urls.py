from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register, name="register"),
    path("logout/", views.logout_view, name="logout"),
    path("post-job/", views.post_job, name="post_job"),
    path("rate-job/<int:job_id>/", views.rate_job, name="rate_job"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("profile/<str:username>/", views.profile_detail, name="profile_detail"),
    path("activate/<uidb64>/<token>/", views.activate, name="activate"),
    path("welcome/", views.welcome, name="welcome"),
    path("post-job/", views.post_job, name="post_job"),  # already in your CRUD
    path("resend-activation/", views.resend_activation, name="resend_activation"),




]
