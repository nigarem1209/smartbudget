from django.urls import path
from .views import DashboardView, SpendingTrendView, CategoryAnalyticsView, ForecastView

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('trends/', SpendingTrendView.as_view(), name='trends'),
    path('categories/', CategoryAnalyticsView.as_view(), name='category-analytics'),
    path('forecast/', ForecastView.as_view(), name='forecast'),
]
