from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('COACH', 'Coach'),
        ('TRAINEE', 'Trainee'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='TRAINEE')
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"