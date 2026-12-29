from django.urls import path, include
from . import views
from django.contrib import admin

app_name = "simulator"

urlpatterns = [
    path("", views.index, name= 'index'),
    path("assets/<str:ticker>/", views.asset_detail, name= "asset_detail"),
    path("portfolio/" , views.portfolio_view, name="portfolio"),
    path("assets/<str:ticker>/buy/", views.buy_asset, name="buy_asset"),
    path("assets/<str:ticker>/sell/", views.sell_asset, name="sell_asset"),
    path("register/", views.register, name="register"),
]

