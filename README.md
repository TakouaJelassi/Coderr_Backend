# Coderr Backend

<p align="center">
  <img src="assets/logo_coderr.svg" alt="Coderr Logo" width="160">
</p>

Coderr is a Django REST Framework backend for a freelance marketplace. It provides authentication, role-based profiles, offers, orders, reviews, and landing-page statistics for the matching frontend.

## Tech Stack

- Python
- Django
- Django REST Framework
- Token authentication
- django-filter
- django-cors-headers
- SQLite for local development
- WhiteNoise for static files

## Setup

```bash
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The local API runs at:

```text
http://127.0.0.1:8000/api/
```

## Environment Variables

Create a local `.env` file in the project root:

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=False
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
```

For local development you can set `DEBUG=True` and disable the HTTPS-only settings.

## API Overview

### Authentication

- `POST /api/registration/`
- `POST /api/login/`

### Profiles

- `GET /api/profile/<user_id>/`
- `PATCH /api/profile/<user_id>/`
- `GET /api/profiles/business/`
- `GET /api/profiles/customer/`

### Offers

- `GET /api/offers/`
- `POST /api/offers/`
- `GET /api/offers/<id>/`
- `PATCH /api/offers/<id>/`
- `DELETE /api/offers/<id>/`
- `GET /api/offerdetails/<id>/`

### Orders

- `GET /api/orders/`
- `POST /api/orders/`
- `GET /api/orders/<id>/`
- `PATCH /api/orders/<id>/`
- `DELETE /api/orders/<id>/`
- `GET /api/order-count/<business_user_id>/`
- `GET /api/completed-order-count/<business_user_id>/`

### Reviews

- `GET /api/reviews/`
- `POST /api/reviews/`
- `GET /api/reviews/<id>/`
- `PATCH /api/reviews/<id>/`
- `DELETE /api/reviews/<id>/`

### Base Info

- `GET /api/base-info/`

## Roles and Permissions

- Customer users can create orders and reviews.
- Business users can create offers and update the status of orders assigned to them.
- Offer updates and deletion are restricted to the offer owner.
- Order snapshot fields such as title, price, features, and users are read-only after creation.
- Reviews keep their original reviewed business user after creation.

## Validation Rules

- Registrations use Django password validation.
- Offers must include exactly one `basic`, one `standard`, and one `premium` tier.
- Offer prices cannot be negative.
- Delivery time must be at least one day.
- Revisions must be `-1` for unlimited revisions or greater.
- Reviews require a rating from 1 to 5.

## Checks and Tests

```bash
python manage.py check
python manage.py check --deploy
python manage.py test
```

The test suite includes regression tests for the main permission and data-integrity rules.
