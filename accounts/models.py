from django.db import models
from django.contrib.auth.models import User

class Parent(models.Model):
    EDUCATION_CHOICES = [
        ('fundamental', 'Fundamental'),
        ('medio', 'Médio'),
        ('superior', 'Superior'),
        ('pos', 'Pós-graduação'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    profession = models.CharField(max_length=100, null=True, blank=True)
    education = models.CharField(max_length=20, choices=EDUCATION_CHOICES, null=True, blank=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"

class Child(models.Model):
    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name='children')
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=128, null=True, blank=True) # Armazenará a senha com hash
    age = models.PositiveIntegerField()
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    total_xp = models.PositiveIntegerField(default=0)
    total_points = models.IntegerField(default=0)
    missions_completed = models.PositiveIntegerField(default=0)
    badges_earned = models.PositiveIntegerField(default=0)
    ranking_score = models.FloatField(default=0.0)

    def __str__(self):
        return self.name