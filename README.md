# Suresh Mutton Shop

Suresh is a mutton ordering platform with a React customer storefront, a separate admin console, and a Django REST API. Local development uses SQLite; production can use Render PostgreSQL.

## Project structure

```text
backend/   Django REST API, local SQLite / production PostgreSQL, auth, catalog, inventory, orders and reports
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

## Render deployment

The Django settings module is `config.settings` (`backend/config/wsgi.py`). No Render Blueprint file is present; configure the existing services in the Render dashboard.

### Backend web service

- Root Directory: `backend`
- Build Command: `pip install -r requirements.txt && python manage.py collectstatic --no-input`
- Start Command: `gunicorn config.wsgi:application`
- Pre-Deploy Command, when available: `python manage.py migrate --noinput`

Set these backend environment variables in Render:

```text
DEBUG=False
DJANGO_SECRET_KEY=<generate a unique random secret; do not commit it>
ALLOWED_HOSTS=backend-ja3y.onrender.com
CORS_ALLOWED_ORIGINS=https://frontend-5hw2.onrender.com,https://backend-ja3y.onrender.com
CSRF_TRUSTED_ORIGINS=https://frontend-5hw2.onrender.com,https://backend-ja3y.onrender.com
DATABASE_URL=<copy the existing database's Internal Database URL from Render>
```

Use the existing Render database's connection URL; do not create or replace the database. PostgreSQL connections on Render require SSL in production. Settings fail closed if Render is missing `DATABASE_URL` or `DJANGO_SECRET_KEY`, and SQLite is only selected for local development. `ALLOWED_HOSTS` contains the backend host (the frontend is an allowed browser origin, not a Django request host).

### Frontend static site

- Root Directory: `frontend`
- Build Command: `npm install && npm run build`
- Publish Directory: `dist`
- Build-time environment variable: `VITE_API_BASE_URL=https://backend-ja3y.onrender.com/api`

Vite embeds this value during the frontend build, so redeploy the static site after changing it. The API client uses only `VITE_API_BASE_URL`; local development can set it in `frontend/.env` or use the Vite default.

For React Router direct links such as `/register` and `/admin/login`, add a Render Static Site rewrite rule: source `/*`, destination `/index.html`, action `Rewrite`.

### Migrations and initial production admin

Run migrations after configuring the backend environment and before serving traffic. Use Render's Pre-Deploy Command above, or run these in the backend service Shell if the plan has no Pre-Deploy Command:

```sh
python manage.py migrate --noinput
python manage.py showmigrations
python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print(connection.vendor)"
```

Confirm all required migrations show `[X]` and the connection check prints `postgresql`. This preserves existing rows; do not run `flush`, remove migrations, or recreate the database.

To create the initial Django superuser once, temporarily set these **backend service** environment variables in Render:

```text
DJANGO_SUPERUSER_USERNAME=<chosen username>
DJANGO_SUPERUSER_EMAIL=<admin email>
DJANGO_SUPERUSER_PASSWORD=<strong unique password>
```

Then run this once in the backend service Shell:

```sh
python manage.py create_initial_admin
```

The command uses the existing `accounts.User`, assigns Django staff/superuser permissions and the application's `SUPERADMIN` role, creates no duplicate, and never resets an existing account's password. Remove `DJANGO_SUPERUSER_PASSWORD` from the Render environment after successful creation. Do not put credentials in the command, source, or Git.

### Static and uploaded media

WhiteNoise serves collected Django static files from `staticfiles/`; uploaded product/category/shop images are stored under `backend/media/` by the current `FileSystemStorage`. Render's service filesystem is ephemeral, so configure persistent object storage (for example S3-compatible storage such as AWS S3 or Cloudflare R2) before relying on uploaded media in production. No storage credentials or bucket have been provided, so object storage is not configured by this change.

### Deployment smoke checks

1. Render deploy logs show Gunicorn starts with no settings/import errors.
2. `python manage.py shell -c "from django.db import connection; connection.ensure_connection(); print(connection.vendor)"` prints `postgresql`.
3. `python manage.py showmigrations` shows `[X]` for all migrations.
4. Sign in at the Django `/admin/` page with the initial superuser and at the app's `/admin/login`.
5. Open the frontend URL; browser Network requests target `https://backend-ja3y.onrender.com/api/`.
6. Check browser console/network for CORS errors; `CORS_ALLOWED_ORIGINS` must exactly include the frontend origin.
7. Test customer registration, JWT login/refresh, and `GET /api/products/`.
8. Test cart/checkout/order listing with a test customer and verify order rows in PostgreSQL.
9. Test admin product/category/inventory/order management with the `SUPERADMIN` account.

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
