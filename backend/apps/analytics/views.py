from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, Avg
from django.utils import timezone
from django.db.models.functions import TruncMonth, TruncDay
import datetime
from apps.transactions.models import Transaction
from apps.expenses.models import Expense


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_month_start = (month_start - datetime.timedelta(days=1)).replace(day=1)

        txns = Transaction.objects.filter(user=user)
        monthly = txns.filter(transaction_date__gte=month_start)
        last_month = txns.filter(transaction_date__gte=last_month_start, transaction_date__lt=month_start)

        monthly_income = monthly.filter(transaction_type='income').aggregate(t=Sum('amount'))['t'] or 0
        monthly_expenses = monthly.filter(transaction_type='expense').aggregate(t=Sum('amount'))['t'] or 0
        last_income = last_month.filter(transaction_type='income').aggregate(t=Sum('amount'))['t'] or 0
        last_expenses = last_month.filter(transaction_type='expense').aggregate(t=Sum('amount'))['t'] or 0

        try:
            profile = user.profile
            cash_balance = float(profile.cash_balance)
        except:
            cash_balance = 0

        card_balance = sum(c.balance for c in user.bank_cards.filter(is_active=True))

        return Response({
            'total_balance': float(card_balance) + cash_balance,
            'card_balance': float(card_balance),
            'cash_balance': cash_balance,
            'monthly_income': float(monthly_income),
            'monthly_expenses': float(monthly_expenses),
            'savings': float(monthly_income - monthly_expenses),
            'remaining': float(monthly_income - monthly_expenses),
            'income_change': self._pct_change(last_income, monthly_income),
            'expense_change': self._pct_change(last_expenses, monthly_expenses),
        })

    def _pct_change(self, old, new):
        if old == 0:
            return 100 if new > 0 else 0
        return round(float((new - old) / old * 100), 1)


class SpendingTrendView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        months = int(request.query_params.get('months', 6))
        since = timezone.now() - datetime.timedelta(days=30 * months)
        data = (
            Transaction.objects.filter(user=request.user, transaction_date__gte=since)
            .annotate(month=TruncMonth('transaction_date'))
            .values('month', 'transaction_type')
            .annotate(total=Sum('amount'))
            .order_by('month')
        )
        return Response(list(data))


class CategoryAnalyticsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        data = (
            Transaction.objects.filter(
                user=request.user, transaction_type='expense',
                transaction_date__gte=month_start
            )
            .values('category__name', 'category__icon', 'category__color')
            .annotate(total=Sum('amount'), count=Count('id'))
            .order_by('-total')
        )
        return Response(list(data))


class ForecastView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        days_passed = now.day
        days_in_month = 30
        expenses_so_far = Transaction.objects.filter(
            user=request.user, transaction_type='expense',
            transaction_date__gte=month_start
        ).aggregate(t=Sum('amount'))['t'] or 0
        daily_avg = float(expenses_so_far) / days_passed if days_passed > 0 else 0
        projected = daily_avg * days_in_month
        return Response({
            'expenses_so_far': float(expenses_so_far),
            'daily_average': round(daily_avg, 0),
            'projected_monthly': round(projected, 0),
            'days_passed': days_passed,
            'days_remaining': days_in_month - days_passed,
        })
