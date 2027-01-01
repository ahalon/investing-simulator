from django.shortcuts import render, get_object_or_404, redirect
from .models import Asset, Portfolio, Transaction
from django.contrib.auth.decorators import login_required
from .forms import TradeAssetForm
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction
from decimal import Decimal
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm


def index(request):
    assets = Asset.objects.order_by("ticker")
    context = {
        "assets": assets,
    }
    return render (request, "simulator/index.html", context)

def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome {user.username}. Your account has been created")
            return redirect("simulator:portfolio")

    else:
        form = UserCreationForm()

    context = {"form": form,}

    return render(request, "simulator/register.html", context)


def asset_detail(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    form = TradeAssetForm()
    owned_quantity = Decimal("0")

    if request.user.is_authenticated:
        portfolio, _ = Portfolio.objects.get_or_create(user=request.user)
        owned_quantity = portfolio.get_asset_quantity(asset)

    context = {
        "asset": asset,
        "form": form,
        "owned_quantity": owned_quantity,
    }
    return render(request, "simulator/asset_detail.html", context)

@login_required
def portfolio_view(request):
    portfolio, created = Portfolio.objects.get_or_create(user = request.user)
    holdings = portfolio.get_holdings()
    holdings_value = sum((item["value"] for item in holdings), Decimal("0"))
    transactions = (Transaction.objects.filter(portfolio=portfolio).select_related("asset").order_by("-created_at"))
    total_value = portfolio.balance + holdings_value

    initial_balance = Decimal("100000.00")
    total_pnl = (total_value - initial_balance).quantize(Decimal("0.01"))
    total_pnl_pct = (total_pnl / initial_balance * Decimal("100")).quantize(Decimal("0.01"))


    context = {
        "portfolio": portfolio,
        "transactions": transactions,
        "total_value": total_value,
        "total_pnl": total_pnl,
        "total_pnl_pct": total_pnl_pct,
        "holdings": holdings,
    }

    return render(request, "simulator/portfolio.html", context)

@login_required
@require_POST
def buy_asset(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    form = TradeAssetForm(request.POST)

    if not form.is_valid():
        messages.error(request, "Invalid quantity")
        return redirect("simulator:asset_detail", ticker = asset.ticker)


    quantity = form.cleaned_data["quantity"]
    total_cost = quantity * asset.price

    with transaction.atomic():
        portfolio, created = Portfolio.objects.get_or_create(user = request.user)

        if portfolio.balance < total_cost:
            messages.error(request, f"You don't have enough cash. Price is {total_cost}, your balance is {portfolio.balance}")
            return redirect("simulator:asset_detail", ticker = asset.ticker)

        portfolio.balance -= total_cost
        portfolio.save()

        Transaction.objects.create(
            portfolio=portfolio,
            asset=asset,
            transaction_type=Transaction.TransactionType.BUY,
            quantity=quantity,
            price_at_execution=asset.price,
        )

    messages.success(request, f"You bought {quantity} of {asset.name} for {total_cost}. ")
    return redirect("simulator:portfolio")


@login_required
@require_POST
def sell_asset(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    form = TradeAssetForm(request.POST)

    if not form.is_valid():
            messages.error(request, "Invalid quantity")
            return redirect("simulator:asset_detail", ticker = asset.ticker)


    quantity = form.cleaned_data["quantity"]
    total_value = quantity * asset.price


    with transaction.atomic():
        portfolio, created = Portfolio.objects.get_or_create(user=request.user)

        if portfolio.get_asset_quantity(asset) < quantity:
            messages.error(request, f"You can't sell more than you have. You got {portfolio.get_asset_quantity(asset)}")
            return redirect("simulator:asset_detail", ticker = asset.ticker)

        portfolio.balance += total_value
        portfolio.save()


        Transaction.objects.create(
                    portfolio=portfolio,
                    asset=asset,
                    transaction_type=Transaction.TransactionType.SELL,
                    quantity=quantity,
                    price_at_execution=asset.price,
                )

    messages.success(request, f"You sold {quantity} of {asset.name} for {total_value}. ")
    return redirect("simulator:portfolio")



    
