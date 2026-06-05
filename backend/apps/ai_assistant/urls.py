from django.urls import path
from .views import AIChatView, ChatHistoryView, AIInsightView, TextParseView

urlpatterns = [
    path('chat/', AIChatView.as_view(), name='ai-chat'),
    path('history/', ChatHistoryView.as_view(), name='chat-history'),
    path('insights/', AIInsightView.as_view(), name='ai-insights'),
    path('parse-text/', TextParseView.as_view(), name='parse-text'),
]
