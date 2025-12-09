from django import forms
from .models import Job
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["county", "subcounty", "category", "contact_number", "distance", "document"]

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    county = forms.CharField(max_length=100)
    subcounty = forms.CharField(max_length=100)
    category = forms.ChoiceField(choices=Profile._meta.get_field("category").choices)
    contact_number = forms.CharField(max_length=15)
    distance = forms.DecimalField(max_digits=5, decimal_places=2)
    document = forms.FileField(required=False)

    def clean_email(self):
        email = self.cleaned_data["email"]
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already in use.")
        return email
    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2", "county", "subcounty", "category", "contact_number", "distance", "document"]

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ["title", "description", "location", "image_url"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "image_url": forms.URLInput(attrs={"class": "form-control"}),
        }
    def clean_title(self):
        title = self.cleaned_data.get("title")
        if "badword" in title.lower():
            raise forms.ValidationError("Inappropriate word found in title.")
        return title
    def clean_description(self):
        description = self.cleaned_data.get("description")
        if len(description) < 10:
            raise forms.ValidationError("Description must be at least 10 characters long.")
        return description  
    def clean_location(self):
        location = self.cleaned_data.get("location")
        if not location:
            raise forms.ValidationError("Location cannot be empty.")
        return location
    def clean_image_url(self):
        image_url = self.cleaned_data.get("image_url")
        if image_url and not image_url.startswith("http"):
            raise forms.ValidationError("Image URL must start with http or https.")
        return image_url
    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get("title")
        description = cleaned_data.get("description")
        if title and description and title.lower() in description.lower():
            raise forms.ValidationError("Description should not contain the title.")
        return cleaned_data
class RatingForm(forms.Form):   
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]  # 1 to 5 stars
    rating = forms.ChoiceField(choices=RATING_CHOICES, widget=forms.RadioSelect)
    