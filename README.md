# 4A-ISI-TP5 Backend Application

Design and analysis: [DESIGN.md](DESIGN.md)

## Collaborators

- [Peter](https://github.com/PeterHackz)
- [Elie-AbdelNour](https://github.com/Elie-AbdelNour)

## Other repositories

- [4a-isi-projet-db](https://github.com/Elie-AbdelNour/4a-isi-projet-db) (submodule in `database/`)
- [4a-isi-projet-front](https://github.com/Elie-AbdelNour/4a-isi-projet-front) (submodule in `front/`)

## Setup

```sh
git clone --recurse-submodules https://github.com/Elie-AbdelNour/4a-isi-projet-back.git
cd 4a-isi-projet-back
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .example.env .env
```

### Database

```sh
sqlite3 -bail pol-eat-heck.db < database/migrations/001_initial_schema.sql
```

### Run

```sh
fastapi dev
```

## Routes

All routes start with `/api`. Full docs at `/docs`.

Users
- `POST /signup`
- `POST /login`
- `POST /logout`
- `GET /me`
- `PATCH /me/password`
- `GET /users` (admin)
- `PATCH /users/{id}` (admin)

Products
- `GET /products`
- `GET /products/{id}`
- `POST /products` (admin)
- `PATCH /products/{id}` (admin)
- `DELETE /products/{id}` (admin)

Menus
- `GET /menus`
- `GET /menus/{id}`
- `POST /menus` (admin)
- `PATCH /menus/{id}` (admin)
- `DELETE /menus/{id}` (admin)
- `POST /menus/{id}/availabilities` (admin)
- `DELETE /menus/{id}/availabilities/{availability_id}` (admin)

Closure days
- `GET /closures`
- `POST /closures` (admin)
- `DELETE /closures/{day}` (admin)

Orders
- `POST /orders`
- `GET /me/orders`
- `POST /orders/{id}/cancel`
- `GET /orders` (admin)
- `PATCH /orders/{id}` (admin)
