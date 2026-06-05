from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum
from .models import Expense
from .serializers import ExpenseSerializer

class ExpenseViewSet(viewsets.ModelViewSet):
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'payment_type']
    search_fields = ['title', 'note']
    ordering_fields = ['expense_date', 'amount']
    ordering = ['-expense_date']

    def get_queryset(self):
        qs = Expense.objects.filter(user=self.request.user)
        date_from = self.request.query_params.get('date_from')
        date_to = self.request.query_params.get('date_to')
        if date_from:
            qs = qs.filter(expense_date__gte=date_from)
        if date_to:
            qs = qs.filter(expense_date__lte=date_to)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'])
    def scan_receipt(self, request):
        image = request.FILES.get('image')
        if not image:
            return Response({'error': 'No image provided.'}, status=status.HTTP_400_BAD_REQUEST)
        # Placeholder OCR response
        return Response({
            'store_name': 'Korzinka',
            'date': '2024-01-15',
            'total': 125000,
            'items': [{'name': 'Bread', 'price': 8000}, {'name': 'Milk', 'price': 12000}],
            'message': 'Receipt scanned. Please verify and save.'
        })

    @action(detail=False, methods=['post'])
    def add_from_text(self, request):
        text = request.data.get('text', '')
        if not text:
            return Response({'error': 'Text is required.'}, status=status.HTTP_400_BAD_REQUEST)
        # Simple text parser
        import re
        amount_match = re.search(r'(\d[\d\s]*)\s*so\'?m', text, re.IGNORECASE)
        amount = int(amount_match.group(1).replace(' ', '')) if amount_match else 0
        t_type = 'income' if any(w in text.lower() for w in ['oldim', 'keldim', 'olingan']) else 'expense'
        return Response({
            'parsed': {
                'text': text,
                'amount': amount,
                'type': t_type,
                'category_guess': 'Boshqa',
            },
            'message': 'Parsed successfully. Confirm to save.'
        })
