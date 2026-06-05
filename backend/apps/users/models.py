from django.contrib.auth.models import AbstractUser
from django.db import models
import uuid


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    is_premium = models.BooleanField(default=False)
    is_email_verified = models.BooleanField(default=False)
    language = models.CharField(max_length=5, default='uz', choices=[('uz','Uzbek'),('ru','Russian'),('en','English')])
    theme = models.CharField(max_length=10, default='dark', choices=[('dark','Dark'),('light','Light')])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    monthly_income = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    monthly_budget = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    cash_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    currency = models.CharField(max_length=5, default='UZS')
    timezone = models.CharField(max_length=50, default='Asia/Tashkent')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_profiles'

    def __str__(self):
        return f"Profile of {self.user.email}"


class BankCard(models.Model):
    CARD_TYPES = [('visa','Visa'),('mastercard','Mastercard'),('uzcard','UZCard'),('humo','Humo')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bank_cards')
    card_name = models.CharField(max_length=100)
    card_number_last4 = models.CharField(max_length=4)
    card_type = models.CharField(max_length=20, choices=CARD_TYPES, default='uzcard')
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    color = models.CharField(max_length=7, default='#6366f1')
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'bank_cards'

    def __str__(self):
        return f"{self.card_name} *{self.card_number_last4}"
