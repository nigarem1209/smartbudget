from rest_framework import serializers, viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Subscription, Payment

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = '__all__'
        read_only_fields = ('user',)

class SubscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Subscription.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def upgrade(self, request):
        plan = request.data.get('plan', 'premium')
        sub, _ = Subscription.objects.get_or_create(user=request.user)
        sub.plan = plan
        sub.save()
        request.user.is_premium = (plan != 'free')
        request.user.save(update_fields=['is_premium'])
        return Response({'message': f'Plan upgraded to {plan}!', 'subscription': SubscriptionSerializer(sub).data})
