# Rivyou Product Search API

Django REST Framework backend with JWT authentication, product CRUD, CSV import, and smart product search.

## Features

- JWT register, login, and logout
- Product create, detail, category listing, and CSV import
- Smart search with:
  - AND-based keyword matching across product name, description, and tags
  - relevance scoring: name `+10`, tags `+5`, description `+2`
  - typo tolerance for minor spelling mistakes
  - paginated results sorted by highest relevance
- Autocomplete suggestions at `/api/products/suggestions`
- Swagger docs at `/api/docs/`

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create `.env`:

```env
SECRET_KEY=replace-this-with-a-secure-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=rivyou_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

Create the PostgreSQL database, then run:

```bash
python manage.py migrate
python manage.py runserver
```

## API

All product endpoints require:

```text
Authorization: Bearer <access_token>
```

Auth:

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
```

Products:

```text
POST /api/products/
GET  /api/products/<id>
GET  /api/products/category/<category>
GET  /api/products/search?q=fast charger&page=1&page_size=20
GET  /api/products/search?q=charger&category=Chargers
GET  /api/products/suggestions?q=cha
```

Suggestion response:

```json
[
  {
    "id": 1,
    "name": "Fast USB-C Charger"
  }
]
```

## CSV Import

CSV columns:

```csv
product_name,product_description,category,tags
Samsung Galaxy S24,Flagship smartphone,Smartphones,"5g,camera"
```

Import:

```bash
python manage.py import_products products_data.csv
```

## Tests

```bash
$env:USE_SQLITE_FOR_TESTS="True"
python manage.py test
```
