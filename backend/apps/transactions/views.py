from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, Q
from django.utils import timezone
import datetime
from .models import Transaction
from .serializers import TransactionSerializer, TransactionCreateSerializer
from apps.categories.models import Category


class TransactionViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['transaction_type', 'payment_method', 'status', 'category']
    search_fields = ['title', 'description', 'merchant_name']
    ordering_fields = ['transaction_date', 'amount', 'created_at']
    ordering = ['-transaction_date']

    def get_queryset(self):
        qs = Transaction.objects.filter(user=self.request.user)
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(transaction_date__date__gte=date_from)
        if date_to:
            qs = qs.filter(transaction_date__date__lte=date_to)
        return qs

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return TransactionCreateSerializer
        return TransactionSerializer

    def perform_create(self, serializer):
        transaction = serializer.save(user=self.request.user)
        # Auto-categorize if no category
        if not transaction.category:
            self._auto_categorize(transaction)

    def _auto_categorize(self, transaction):
        from apps.categories.models import AICategory
        keyword_map = {
            'atto': 'Transport', 'korzinka': 'Oziq-ovqat', 'uzum': 'Oziq-ovqat',
            'yandex': 'Transport', 'beeline': 'Aloqa', 'ucell': 'Aloqa',
            'makro': 'Oziq-ovqat', 'baraka': 'Oziq-ovqat', 'humans': 'Aloqa',
            'metro': 'Transport', 'click': 'Moliyaviy', 'payme': 'Moliyaviy',
        }
        title_lower = transaction.title.lower()
        for keyword, cat_name in keyword_map.items():
            if keyword in title_lower:
                try:
                    cat = Category.objects.get(name__icontains=cat_name, is_default=True)
                    transaction.category = cat
                    transaction.ai_categorized = True
                    transaction.ai_confidence = 0.85
                    transaction.save(update_fields=['category', 'ai_categorized', 'ai_confidence'])
                except Category.DoesNotExist:
                    pass
                break

    @action(detail=False, methods=['get'])
    def summary(self, request):
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        qs = self.get_queryset().filter(transaction_date__gte=month_start)
        income = qs.filter(transaction_type='income').aggregate(total=Sum('amount'))['total'] or 0
        expenses = qs.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total'] or 0
        return Response({
            'monthly_income': float(income),
            'monthly_expenses': float(expenses),
            'balance': float(income - expenses),
            'savings': float(income - expenses) if income > expenses else 0,
        })

    @action(detail=False, methods=['get'])
    def by_category(self, request):
        qs = self.get_queryset().filter(transaction_type='expense')
        data = qs.values('category__name', 'category__icon', 'category__color').annotate(
            total=Sum('amount'), count=Count('id')
        ).order_by('-total')
        return Response(list(data))
