# BookNest – Full-Stack Online Bookstore

A learning/demo full-stack bookstore built with React + Vite, Django REST Framework, SQLite and JWT authentication.

## Requirements
- Python 3.13 recommended
- Node.js 20.19+ (Node 26 should work with the Vite version used here)
- npm

## Run on Windows

### 1. Backend
Open PowerShell in the `backend` folder:

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py makemigrations store
python manage.py migrate
python manage.py seed_books
python manage.py runserver 8000
```

If PowerShell blocks activation, run this once in that terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 2. Frontend
Open a second terminal in the `frontend` folder:

```powershell
Copy-Item .env.example .env
npm install
npm run dev
```

Open http://localhost:5173

## Demo accounts
- Seller: `seller` / `BookNest@123`
- Reader: `reader` / `BookNest@123`

## Main API routes
- POST `/api/auth/register/`
- POST `/api/auth/login/`
- GET `/api/auth/me/` (current signed-in user)
- POST `/api/auth/refresh/`
- GET `/api/books/`
- GET `/api/books/:id/`
- GET/POST `/api/cart/`
- PATCH/DELETE `/api/cart/items/:id/`
- POST `/api/checkout/`
- GET `/api/orders/`
- GET `/api/orders/:id/`
- POST `/api/orders/:id/cancel/`
- GET/POST `/api/seller/books/`
- PATCH/DELETE `/api/seller/books/:id/`
- GET `/api/seller/orders/`
- PATCH `/api/seller/items/:id/status/`
- GET `/api/seller/dashboard/`

## Notes
- Card is a demo payment selection only; no real payment gateway is connected.
- This is a local development/demo project. Before production, configure environment secrets, HTTPS, secure token storage, robust logout token blacklisting, payment gateway, tests, and deployment settings.
