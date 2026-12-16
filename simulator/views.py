from django.shortcuts import render, get_object_or_404, redirect
from .models import Asset, Portfolio, Transaction
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .forms import BuyAssetForm
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db import transaction



def index(request):
    assets = Asset.objects.order_by("ticker")
    context = {
        "assets": assets,
    }
    return render (request, "simulator/index.html", context)

def asset_detail(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    form = BuyAssetForm()
    context = {
        "asset": asset,
        "form" : form,

    }
    return render(request, "simulator/asset_detail.html", context)

@login_required
def portfolio_view(request):
    portfolio, created = Portfolio.objects.get_or_create(user = request.user)
    transactions = (Transaction.objects.filter(portfolio=portfolio).select_related("asset").order_by("-created_at"))

    context = {"portfolio": portfolio,
               "transactions": transactions,}

    return render(request, "simulator/portfolio.html", context)

@login_required
@require_POST
def buy_asset(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    form = BuyAssetForm(request.POST)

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

    
