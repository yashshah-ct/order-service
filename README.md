# Order Service

Microservice for order management. Validates JWT via User Service JWKS. Publishes order.created, consumes user.created.

## Endpoints

- POST /orders - Create order (JWT required)
- GET /orders/{id} - Get order (JWT required)
- GET /orders?user_id= - List orders by user_id
- GET /files/{path} - Read file (internal)
- GET /health - Health check
- GET /metrics - Prometheus metrics

## Run

```bash
docker compose up --build
```

Service runs on port 8001 (mapped from 8000).
