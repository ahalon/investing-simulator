from django.shortcuts import render, get_object_or_404
from .models import Asset, Portfolio, Transaction
from django.contrib.auth.decorators import login_required


def index(request):
    assets = Asset.objects.order_by("ticker")
    context = {
        "assets": assets,
    }
    return render (request, "simulator/index.html", context)

def asset_detail(request, ticker):
    asset = get_object_or_404(Asset, ticker=ticker.upper())
    context = {
        "asset": asset,

    }
    return render(request, "simulator/asset_detail.html", context)

@login_required
def portfolio_view(request):
    portfolio, created = Portfolio.objects.get_or_create(user = request.user)
    transactions = (Transaction.objects.filter(portfolio=portfolio).select_related("asset").order_by("-created_at"))

    context = {"portfolio": portfolio,
               "transactions": transactions,}

    return render(request, "simulator/portfolio.html", context)