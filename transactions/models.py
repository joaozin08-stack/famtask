from django.db import models
from accounts.models import Child

class Transaction(models.Model):
    TRANSACTION_TYPES = (
        ('earn', 'Ganho'),
        ('spend', 'Gasto'),
    )
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='transactions')
    amount = models.IntegerField()
    description = models.CharField(max_length=200)
    transaction_type = models.CharField(max_length=5, choices=TRANSACTION_TYPES)
    date = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.child.name} - {self.amount} - {self.description}"