from django.db import models
import uuid


class Category(models.Model):
    CATEGORY_TYPES = [('income','Income'),('expense','Expense'),('both','Both')]
    ICONS = [
        ('🍕','Food'),('🚗','Transport'),('🎓','Education'),('🏠','Housing'),
        ('💊','Health'),('🎮','Entertainment'),('👔','Clothing'),('✈️','Travel'),
        ('💡','Utilities'),('📱','Communication'),('💰','Income'),('🎁','Gift'),
        ('🏦','Banking'),('🛒','Shopping'),('💪','Sport'),('🐾','Pets'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='categories', null=True, blank=True)
    name = models.CharField(max_length=100)
    name_uz = models.CharField(max_length=100, blank=True)
    name_ru = models.CharField(max_length=100, blank=True)
    icon = models.CharField(max_length=10, default='💰')
    color = models.CharField(max_length=7, default='#6366f1')
    category_type = models.CharField(max_length=10, choices=CATEGORY_TYPES, default='expense')
    is_default = models.BooleanField(default=False)
    ai_keywords = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class AICategory(models.Model):
    """AI-learned category mapping for auto-categorization"""
    keyword = models.CharField(max_length=200, unique=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    confidence = models.FloatField(default=1.0)
    usage_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_categories'

    def __str__(self):
        return f"{self.keyword} → {self.category.name}"
