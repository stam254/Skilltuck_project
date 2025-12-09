from django.db import models
from django.contrib.auth.models import User
WORK_CATEGORIES = [
    ("mechanic", "Mechanic"),
    ("plumber", "Plumber"),
    ("electrician", "Electrician"),
    ("carpenter", "Carpenter"),
    ("driver", "Driver"),
]


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    county = models.CharField(max_length=100)
    subcounty = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=WORK_CATEGORIES)
    contact_number = models.CharField(max_length=15)
    distance = models.DecimalField(max_digits=5, decimal_places=2, help_text="Distance in km")
    document = models.FileField(upload_to="documents/", blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.category}"
    
class Job(models.Model):
    employer = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=100)
    image_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
    def average_rating(self):
        ratings = self.ratings.all()
        if ratings:
            return sum(r.value for r in ratings) / len(ratings)
        return 0

class Rating(models.Model):
    job = models.ForeignKey(Job, related_name="ratings", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    value = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # 1–5 stars
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('job', 'user')  # one rating per user per job
        
