from django.db import models
import uuid


class Family(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    owner = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='owned_families')
    invite_code = models.CharField(max_length=10, unique=True)
    monthly_budget = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'families'
        verbose_name_plural = 'Families'

    def __str__(self):
        return self.name


class FamilyMember(models.Model):
    ROLES = [('father','Ota'),('mother','Ona'),('child','Farzand'),('other','Boshqa')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    family = models.ForeignKey(Family, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey('users.User', on_delete=models.CASCADE, related_name='family_memberships')
    role = models.CharField(max_length=10, choices=ROLES, default='other')
    spending_limit = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    is_approved = models.BooleanField(default=False)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'family_members'
        unique_together = ['family', 'user']
