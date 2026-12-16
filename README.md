# Investing Simulator

A minimal paper-trading web application built with Django to simulate buying and tracking financial assets with virtual cash. Developed manually from scratch as a focused learning project to build solid fundamentals in Django's MVT architecture, ORM, forms, and transactional data integrity.

## Status

**Work in Progress (WIP)** — Core models, admin configuration, portfolio view, and the asset purchase flow are implemented. Holdings aggregation, selling, and automated tests are in progress.

## Tech Stack

- **Python** `>=3.14`
- **Django** `>=6.1.4`
- **Database:** SQLite (default local setup)
- **Dependency Management:** `uv` (`pyproject.toml`, `uv.lock`)

## Currently Implemented

- **Data Models (`simulator/models.py`)**
  - `Asset`: unique ticker, name, and fixed-precision `DecimalField` price with `MinValueValidator`.
  - `Portfolio`: `OneToOneField` to `settings.AUTH_USER_MODEL`, starting virtual cash balance (`DecimalField`), and creation timestamp.
  - `Transaction`: immutable trade record linked to `Portfolio` (`CASCADE`) and `Asset` (`PROTECT`), `BUY`/`SELL` `TextChoices`, decimal `quantity`, `price_at_execution`, and `created_at`.
- **Views & Routing (`simulator/views.py`, `simulator/urls.py`)**
  - `/simulator/` — list of available assets ordered by ticker.
  - `/simulator/assets/<ticker>/` — asset detail view with purchase form for authenticated users.
  - `/simulator/assets/<ticker>/buy/` — `@login_required`, `@require_POST` purchase handler using `BuyAssetForm`, balance validation, `transaction.atomic()` for consistent balance/transaction updates, Django `messages`, and Post/Redirect/Get.
  - `/simulator/portfolio/` — `@login_required` portfolio page (`get_or_create` portfolio) showing cash balance and transaction history queried with `select_related("asset")`.
- **Templates & Admin**
  - Namespaced Django templates (`simulator/templates/simulator/`) using `base.html` inheritance, reverse URL resolution (`{% url %}`), CSRF protection, and flash messages.
  - Custom `ModelAdmin` registrations for `Asset`, `Portfolio`, and `Transaction` at `/admin/`.

## Running Locally

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

1. Log in at `http://127.0.0.1:8000/admin/` and add a few `Asset` records.
2. Open `http://127.0.0.1:8000/simulator/` to browse assets, execute purchases, and view your portfolio.

## Next Steps

- Compute current asset holdings and total portfolio valuation from `Transaction` history.
- Add `SELL` transaction flow with holdings validation.
- Add user login, logout, and registration views outside `/admin/`.
- Add unit and view tests in `simulator/tests.py`.
