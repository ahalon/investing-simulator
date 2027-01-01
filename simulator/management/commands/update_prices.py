from decimal import Decimal, InvalidOperation
import yfinance as yf
from django.core.management.base import BaseCommand
from simulator.models import Asset


class Command(BaseCommand):
    help = "Fetches latest market prices from Yahoo Finance and updates all assets in the database."

    def handle(self, *args, **options):
        assets = Asset.objects.all()

        if not assets.exists():
            self.stdout.write(self.style.WARNING("No assets found in the database."))
            return

        updated_count = 0

        for asset in assets:
            try:
                ticker_obj = yf.Ticker(asset.ticker)
                info = ticker_obj.info
                raw_price = info.get("currentPrice") or info.get("regularMarketPrice")

                if raw_price is None:
                    self.stdout.write(
                        self.style.WARNING(f"[{asset.ticker}] Price not available.")
                    )
                    continue

                new_price = Decimal(str(raw_price)).quantize(Decimal("0.0001"))

                if new_price <= Decimal("0"):
                    self.stdout.write(
                        self.style.WARNING(f"[{asset.ticker}] Ignored non-positive price: {new_price}")
                    )
                    continue

                old_price = asset.price
                asset.price = new_price
                asset.save(update_fields=["price"])
                updated_count += 1

                self.stdout.write(
                    self.style.SUCCESS(f"[{asset.ticker}] {old_price} -> {new_price}")
                )

            except (InvalidOperation, ValueError, KeyError) as exc:
                self.stdout.write(
                    self.style.ERROR(f"[{asset.ticker}] Invalid price format: {exc}")
                )
            except Exception as exc:
                self.stdout.write(
                    self.style.ERROR(f"[{asset.ticker}] Failed to fetch price: {exc}")
                )

        self.stdout.write(
            self.style.SUCCESS(f"Done. Updated {updated_count} of {assets.count()} assets.")
        )
