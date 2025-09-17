from django.db import models
from accounts.models import Parent

class RankingWeight(models.Model):
    parent = models.OneToOneField(Parent, on_delete=models.CASCADE)
    points_weight = models.FloatField(default=0.5)
    missions_weight = models.FloatField(default=0.3)
    badges_weight = models.FloatField(default=0.2)

    def __str__(self):
        return f"Pesos para {self.parent.user.username}"