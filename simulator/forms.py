from django import forms
from django.core.validators import MinValueValidator
from decimal import Decimal


class TradeAssetForm(forms.Form):
    quantity = forms.DecimalField(max_digits=14, decimal_places = 6, validators=[MinValueValidator(Decimal('0.000001'))])
    
    