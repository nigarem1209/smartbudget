from rest_framework import serializers, viewsets, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Family, FamilyMember
import random, string

class FamilyMemberSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    class Meta:
        model = FamilyMember
        fields = '__all__'

class FamilySerializer(serializers.ModelSerializer):
    members = FamilyMemberSerializer(many=True, read_only=True)
    class Meta:
        model = Family
        fields = '__all__'
        read_only_fields = ('owner', 'invite_code')

class FamilyViewSet(viewsets.ModelViewSet):
    serializer_class = FamilySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Family.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        family = serializer.save(owner=self.request.user, invite_code=code)
        FamilyMember.objects.create(family=family, user=self.request.user, role='father', is_approved=True)

    @action(detail=False, methods=['post'])
    def join(self, request):
        code = request.data.get('invite_code')
        role = request.data.get('role', 'other')
        try:
            family = Family.objects.get(invite_code=code)
            member, created = FamilyMember.objects.get_or_create(
                family=family, user=request.user, defaults={'role': role}
            )
            return Response({'message': 'Joined family!', 'family': FamilySerializer(family).data})
        except Family.DoesNotExist:
            return Response({'error': 'Invalid invite code.'}, status=status.HTTP_404_NOT_FOUND)
