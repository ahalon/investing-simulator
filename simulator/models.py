from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.conf import settings


class Asset(models.Model):
    name = models.CharField(max_length=100)
    ticker = models.CharField(max_length=6, unique=True)
    price=models.DecimalField(max_digits=20, decimal_places=4, validators=[MinValueValidator(Decimal("0.0001"))])

    def __str__(self):
        return f"{self.ticker} - {self.name}"



class Portfolio(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name = "portfolio"
    )

    balance = models. DecimalField(max_digits = 20, decimal_places = 4, default = Decimal("100000.0000"), validators = [MinValueValidator(Decimal('0.00'))] )
    created_at = models.DateTimeField(auto_now_add=True)

    def get_asset_quantity(self, asset):
        total = Decimal("0")
        transactions = self.transactions.filter(asset=asset)

        for tx in transactions:
            if tx.transaction_type == Transaction.TransactionType.BUY:
                total += tx.quantity
            elif tx.transaction_type == Transaction.TransactionType.SELL:
                total -= tx.quantity

        return total

    def get_holdings(self):
        holdings_map = {}
        transactions = (
            self.transactions.select_related("asset")
            .order_by("created_at", "id")
        )

        for tx in transactions:
            asset = tx.asset
            if asset not in holdings_map:
                holdings_map[asset] = {
                    "quantity": Decimal("0"),
                    "cost_basis": Decimal("0"),
                }

            entry = holdings_map[asset]

            if tx.transaction_type == "BUY":
                entry["quantity"] += tx.quantity
                entry["cost_basis"] += tx.quantity * tx.price_at_execution
            elif tx.transaction_type == "SELL":
                if entry["quantity"] > Decimal("0"):
                    avg_price = entry["cost_basis"] / entry["quantity"]
                    entry["cost_basis"] -= tx.quantity * avg_price
                    entry["quantity"] -= tx.quantity

                # Zabezpieczenie przed mikroskopijnymi resztkami po dzieleniu przy sprzedaży 100% pozycji
                if entry["quantity"] <= Decimal("0"):
                    entry["quantity"] = Decimal("0")
                    entry["cost_basis"] = Decimal("0")

        holdings = []
        for asset, entry in holdings_map.items():
            quantity = entry["quantity"]
            cost_basis = entry["cost_basis"]

            if quantity > Decimal("0"):
                value = quantity * asset.price
                avg_buy_price = (cost_basis / quantity).quantize(Decimal("0.0001"))
                profit_loss = (value - cost_basis).quantize(Decimal("0.01"))
                profit_loss_pct = (
                    (profit_loss / cost_basis * Decimal("100")).quantize(Decimal("0.01"))
                    if cost_basis > Decimal("0")
                    else Decimal("0.00")
                )

                holdings.append({
                    "asset": asset,
                    "quantity": quantity,
                    "value": value.quantize(Decimal("0.01")),
                    "avg_buy_price": avg_buy_price,
                    "profit_loss": profit_loss,
                    "profit_loss_pct": profit_loss_pct,
                })

        return holdings


    def __str__(self):
        return f"Portfolio: {self.user.username}"

class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        BUY = "BUY" , "Buy"
        SELL = "SELL", "Sell"

    portfolio = models.ForeignKey('Portfolio',
                              on_delete = models.CASCADE,
                              related_name = 'transactions')

    asset = models.ForeignKey('Asset',
                          on_delete = models.PROTECT,
                          related_name='transactions')

    transaction_type = models.CharField(
                        max_length = 4, choices = TransactionType.choices)

    quantity = models.DecimalField(
        max_digits=14,
        decimal_places=6,
        validators=[MinValueValidator(Decimal('0.000001'))]
    )
    price_at_execution = models.DecimalField(
        max_digits=20,
        decimal_places=4,
        validators=[MinValueValidator(Decimal('0.0001'))]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_transaction_type_display()} {self.quantity} {self.asset} @ {self.price_at_execution}"
    
