from django.db import models
import uuid


class Goal(models.Model):
    STATUS_CHOICES = [('active','Active'),('completed','Completed'),('paused','Paused')]
    GOAL_TYPES = [
        ('phone','Telefon'),('car','Mashina'),('house','Uy'),('travel','Sayohat'),
        ('education','Ta\'lim'),('emergency','Favqulodda'),('business','Biznes'),('other','Boshqa')
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPES, default='other')
    target_amount = models.DecimalField(max_digits=15, decimal_places=2)
    current_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    monthly_contribution = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    target_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    icon = models.CharField(max_length=10, default='🎯')
    color = models.CharField(max_length=7, default='#6366f1')
    ai_suggestion = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'goals'
        ordering = ['-created_at']

    @property
    def progress_percent(self):
        if self.target_amount > 0:
            return min(float(self.current_amount / self.target_amount * 100), 100)
        return 0

    def __str__(self):
        return self.title


class GoalContribution(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE, related_name='contributions')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    note = models.TextField(blank=True)
    contributed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'goal_contributions'
        ordering = ['-contributed_at']
