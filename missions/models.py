from django.db import models
from accounts.models import Parent, Child

class Mission(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendente'),
        ('completed', 'Concluída pelo Filho'),
        ('approved', 'Aprovada pelo Pai'),
    ]

    parent = models.ForeignKey(Parent, on_delete=models.CASCADE, related_name='missions')
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='missions')
    title = models.CharField(max_length=100)
    description = models.TextField()
    points_reward = models.PositiveIntegerField(default=0)
    xp_reward = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title