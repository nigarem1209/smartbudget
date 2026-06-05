from django.db import models
import uuid


class Transaction(models.Model):
    TRANSACTION_TYPES = [('income','Income'),('expense','Expense'),('transfer','Transfer')]
    PAYMENT_METHODS = [('cash','Cash'),('card','Card'),('online','Online')]
    STATUS_CHOICES = [('completed','Completed'),('pending','Pending'),('failed','Failed')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='transactions')
    category = models.ForeignKey('categories.Category', on_delete=models.SET_NULL, null=True, blank=True)
    bank_card = models.ForeignKey('users.BankCard', on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=5, default='UZS')
    transaction_type = models.CharField(max_length=10, choices=TRANSACTION_TYPES)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS, default='card')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='completed')
    merchant_name = models.CharField(max_length=255, blank=True)
    location = models.CharField(max_length=255, blank=True)
    is_recurring = models.BooleanField(default=False)
    ai_categorized = models.BooleanField(default=False)
    ai_confidence = models.FloatField(default=0.0)
    receipt_image = models.ImageField(upload_to='receipts/', null=True, blank=True)
    receipt_data = models.JSONField(default=dict, blank=True)
    tags = models.JSONField(default=list, blank=True)
    transaction_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transactions'
        ordering = ['-transaction_date']

    def __str__(self):
        return f"{self.title} - {self.amount} {self.currency}"
