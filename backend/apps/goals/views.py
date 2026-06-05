from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Goal, GoalContribution
from .serializers import GoalSerializer, GoalContributionSerializer

class GoalViewSet(viewsets.ModelViewSet):
    serializer_class = GoalSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Goal.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def contribute(self, request, pk=None):
        goal = self.get_object()
        amount = request.data.get('amount', 0)
        note = request.data.get('note', '')
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return Response({'error': 'Invalid amount.'}, status=status.HTTP_400_BAD_REQUEST)
        contribution = GoalContribution.objects.create(goal=goal, amount=amount, note=note)
        goal.current_amount += amount
        if goal.current_amount >= goal.target_amount:
            goal.status = 'completed'
        goal.save()
        return Response({
            'message': 'Contribution added!',
            'contribution': GoalContributionSerializer(contribution).data,
            'goal': GoalSerializer(goal).data,
        })
