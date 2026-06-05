from rest_framework import serializers
from .models import Transaction


class TransactionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_icon = serializers.CharField(source='category.icon', read_only=True)
    category_color = serializers.CharField(source='category.color', read_only=True)
    card_name = serializers.CharField(source='bank_card.card_name', read_only=True)

    class Meta:
        model = Transaction
        fields = '__all__'
        read_only_fields = ('user', 'ai_categorized', 'ai_confidence')


class TransactionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        exclude = ('user', 'ai_categorized', 'ai_confidence')
