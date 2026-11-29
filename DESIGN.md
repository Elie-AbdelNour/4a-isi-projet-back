# Back-end design

```mermaid
flowchart LR
    MAIN[main.py] --> ROUTERS[routers/]
    ROUTERS --> AUTH[auth.py]
    ROUTERS --> DTO[dto/]
    ROUTERS --> MODELS[models/]
    ROUTERS --> QUERIES[queries.py]
    QUERIES --> MODELS
    AUTH --> CONFIG[config.py]
    ROUTERS --> CONFIG
    CONFIG --> SQLITE[(SQLite)]
```

- `routers/`: one file per resource (users, products, menus, closure days, orders)
- `models/`: the database tables
- `dto/`: request and response bodies
- `queries.py`: get a product or a menu, 404 if missing
- `auth.py`: JWT cookie, current user, admin check
- `config.py`: settings and SQLite sessions

```mermaid
sequenceDiagram
    participant F as Front
    participant B as Back
    participant D as Database

    F->>B: POST /api/signup
    B->>D: save user with hashed random password
    B-->>F: password + cookie
    F->>B: protected route with cookie
    B->>D: load user, check if blocked
    B-->>F: response or 401 / 403
```

```mermaid
flowchart TD
    A[POST /api/orders] --> B{past date or closed?}
    B -- yes --> X[400]
    B -- no --> C{each line in stock<br/>and menu available?}
    C -- no --> X
    C -- yes --> D[decrease stock, save price, commit]
```

Security

- Argon2 password hashing
- HttpOnly cookie, token expires after a day
- blocked users are refused on every request
