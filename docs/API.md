# Django demonstration JSON API

Base URL: `http://127.0.0.1:8000/api/v1`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check demo backend |
| GET | `/products?category=Rings&q=oval&sort=price_low` | Filtered public catalogue |
| GET | `/products/kiss-oval-ring` | Product detail |
| GET | `/categories` | Jewellery categories |
| GET | `/offers/active` | Best-of single demo offer |
| GET | `/pricing/currencies` | Illustrative currency rates |
| POST | `/checkout/quote` | Server-stored GBP quote |
| POST | `/checkout/demo-order` | Persist a fake checkout and decrease demo stock |
| POST | `/checkout/bank-transfer` | Returns 503 (disabled) |
| POST | `/concierge/leads` | Save a demonstration enquiry |
| POST | `/newsletter` | Local demo signup |
| GET | `/me/orders?email=...` | **INSECURE DEMO ONLY** order listing by email |
| POST | `/me/orders/<id>/cancel` | Apply simplified demo cancellation |
| POST | `/support/tickets` | Save local demo ticket |
| GET | `/admin/summary` | Demo dashboard metrics |
| GET | `/admin/orders` | Demo order table |
| PATCH | `/admin/orders/<id>` | Update production stage |
| GET/POST | `/admin/products` | Demo catalogue listing/creation |
| PATCH | `/admin/products/<id>` | Edit product price/stock |
| GET | `/admin/enquiries` | Demo enquiries |
| GET | `/admin/events` | Demo activity entries |

Example demo checkout:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/checkout/demo-order \
 -H 'Content-Type: application/json' \
 -d '{"name":"Demo Customer","email":"demo@example.com","country":"UK","address":"1 Demo Road","city":"London","postcode":"N1 1AA","items":[{"product_id":1,"qty":1,"metal":"14K yellow gold","ring_size":"N","diamond_origin":"Lab-grown"}],"promo_code":"WELCOME10"}'
```

Expected: `201`, a `DET-DEMO-` order number, `payment_status: demo_paid`, and a notice that no charge occurred. Only 7 example shipping destinations are allowed.

**Security:** deliberately localhost/demo scoped. There is no production admin auth, real payment, email verification, request throttling, tax assessment or owner-secure portal. This API MUST NOT be deployed to the public Internet.
