# Suresh Mutton Shop

Suresh is a local-first mutton ordering platform with a customer storefront and a separate admin console. Both use the same Django REST API and SQLite database.

## Project structure

```text
backend/   Django REST API, SQLite database, auth, catalog, inventory, orders and reports
frontend/  React + Vite storefront and isolated /admin management application
```

## Local setup

### Backend

```powershell
cd backend
python -m venv .venv
..venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_categories
python manage.py createsuperuser
```

For the shop console, create an explicitly role-scoped account with `python manage.py create_shop_admin --role ADMIN`. The command prompts for a username, email, and password. Start Django with `python manage.py runserver`.

### Frontend

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173`. Customer sign-in is at `/login`; staff sign-in is at `/admin/login`.

## API overview

- `POST /api/auth/register/`, `/api/auth/login/`, `/api/auth/token/refresh/`, `/api/auth/me/`
- `GET /api/products/`, `/api/categories/`; staff can create and update catalog records
- `GET /api/checkout/` returns the next available date; `POST /api/checkout/` creates a COD order
- `/api/orders/`, `/api/inventory/`, `/api/customers/`, `/api/delivery-config/`, `/api/shop-settings/`
- Staff manage coupons at `/api/coupons/`; signed-in customers can check a code at `/api/coupons/validate/`. Checkout always recalculates discount and total on the server.
- `/api/dashboard/` and `/api/reports/` provide staff-only reporting; reports support `?format=xlsx` and `?format=pdf`

Product and inventory quantities are grams; prices and monetary totals are integer paise. Checkout recomputes prices, delivery fees, minimum order, available stock, and the working date on the server. Cutoff and holiday settings use Asia/Kolkata.

Delivery checkout requires a map pin and allows delivery only within 10 km of the shop coordinates configured in Admin → Shop settings. Set `VITE_GOOGLE_MAPS_API_KEY` to use Google Maps; otherwise the free Leaflet/OpenStreetMap picker is used. Coordinates are saved with the order and staff can open the destination in Google Maps. Restrict a browser key to the Maps JavaScript API and your website referrers. The tile URL fallback is configurable with `VITE_MAP_TILES_URL`; visible OpenStreetMap attribution is included. The public Nominatim service is not used for autocomplete or address lookups.

## Current scope

COD is implemented. WhatsApp uses a free `wa.me` click-to-chat link (including an order confirmation message); automated WhatsApp Business API messaging is not configured and may have provider charges. Razorpay, email delivery for password recovery, online hosting, and Android are not configured. Configure the shop address, phone, coordinates, hours, holiday schedule, delivery details, coupons, categories, products, and stock from the admin console before opening orders.
