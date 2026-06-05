from rest_framework import serializers
from .models import Goal, GoalContribution

class GoalContributionSerializer(serializers.ModelSerializer):
    class Meta:
        model = GoalContribution
        fields = '__all__'
        read_only_fields = ('goal',)

class GoalSerializer(serializers.ModelSerializer):
    contributions = GoalContributionSerializer(many=True, read_only=True)
    progress_percent = serializers.ReadOnlyField()
    remaining_amount = serializers.SerializerMethodField()
    months_remaining = serializers.SerializerMethodField()

    class Meta:
        model = Goal
        fields = '__all__'
        read_only_fields = ('user',)

    def get_remaining_amount(self, obj):
        return float(obj.target_amount - obj.current_amount)

    def get_months_remaining(self, obj):
        if obj.monthly_contribution and obj.monthly_contribution > 0:
            remaining = obj.target_amount - obj.current_amount
            return max(0, float(remaining / obj.monthly_contribution))
        return None
