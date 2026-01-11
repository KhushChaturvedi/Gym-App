from django.db import models
from django.contrib.auth.models import User
import uuid
# Create your models here.
 
GOAL_CHOICES = [
    ('bulk','Bulking'),
    ('cut' , 'Cutting'),
    ('maintain' , 'Maintainance'),
    ('strength' , 'Strength')
] 


class UserProfile(models.Model):
     user = models.OneToOneField(User, on_delete=models.CASCADE)

     height_cm = models.FloatField(null=True, blank=True)
     weight_kg = models.FloatField(null=True, blank=True)
     goal = models.CharField(
         max_length=20,
         choices=GOAL_CHOICES,
         null=True,
         blank=True
     )

     def __str__(self):
         return self.user.username

class AuthToken(models.Model):
    user = models.OneToOneField(User , on_delete=models.CASCADE)
    token = models.CharField(max_length=100 , unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.user.username