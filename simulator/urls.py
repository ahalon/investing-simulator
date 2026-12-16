from django.urls import path
from . import views

app_name = "simulator"

urlpatterns = [
    path("", views.index, name= 'index'),
    path("assets/<str:ticker>/", views.asset_detail, name= "asset_detail"),
    path("portfolio/" , views.portfolio_view, name="portfolio"),
    path("assets/<str:ticker>/buy/", views.buy_asset, name="buy_asset")
]

