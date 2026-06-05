from django.db import models
import uuid


class AIInsight(models.Model):
    INSIGHT_TYPES = [
        ('spending_alert','Spending Alert'),('saving_tip','Saving Tip'),
        ('forecast','Forecast'),('category_trend','Category Trend'),('goal_advice','Goal Advice'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='ai_insights')
    insight_type = models.CharField(max_length=20, choices=INSIGHT_TYPES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    data = models.JSONField(default=dict, blank=True)
    is_read = models.BooleanField(default=False)
    is_actionable = models.BooleanField(default=False)
    action_url = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ai_insights'
        ordering = ['-created_at']


class ChatHistory(models.Model):
    ROLES = [('user','User'),('assistant','Assistant')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='chat_history')
    role = models.CharField(max_length=10, choices=ROLES)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chat_history'
        ordering = ['created_at']
