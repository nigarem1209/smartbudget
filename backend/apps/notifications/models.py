from django.db import models
import uuid


class Notification(models.Model):
    NOTIF_TYPES = [
        ('budget_alert','Budget Alert'),('goal_reached','Goal Reached'),
        ('ai_insight','AI Insight'),('spending_limit','Spending Limit'),
        ('system','System'),('welcome','Welcome'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPES, default='system')
    is_read = models.BooleanField(default=False)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
