from django.contrib import admin
from .models import Asset, Portfolio, Transaction


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('ticker', 'name', 'price')
    search_fields = ('ticker', 'name')
    ordering = ('ticker',)



@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance', 'created_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at',)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'transaction_type', 'asset', 'quantity', 'price_at_execution', 'created_at')
    list_filter = ('transaction_type', 'created_at', 'asset')
    search_fields = ('portfolio__user__username', 'asset__ticker', 'asset__name')
    readonly_fields = ('created_at',)
    autocomplete_fields = ('portfolio', 'asset')
