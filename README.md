# DETARA V2 — Client Presentation Demo

**A client-facing demonstration, NOT a production webshop or ERP.**

Designed from the connected **DETARA_V2** Figma file, especially the **Updated**, **Admin**, and **ERP** pages, with features scoped from **DETARA Website & Unified ERP Django Master Plan v2.0 (29 December 2026)**. This package does **not** change any existing live project, domain, Figma file, repository or database.

## Fastest way to show the client (no installation)

1. Extract the ZIP fully (keep its folders together).
2. Double-click **`OPEN-DEMO.html`**.
3. In your browser, browse the storefront, select products, add to bag, complete simulated checkout, and open **ERP preview**.
4. This standalone preview uses browser LocalStorage. It does not connect to SQLite. Orders and stock changes in the standalone preview are retained only in that browser; it is a convenience preview, not the full connected build.

**TIP:** To demonstrate the actual frontend/backend/SQLite integration, run the steps below. The Next.js application, not the standalone preview, is the connected implementation.

## Running the connected demo — Next.js + Django + SQLite

Requirements: Node.js 20+, npm, Python 3.12+, internet access for **first-time package installation**. The backend is a demo and must not be used for real customer data or production.

### Windows

Open PowerShell in the extracted folder and run:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd frontend
npm install
cd ..
.\start-demo.bat
```

If your PowerShell prevents activation, run `.venv\Scripts\python.exe -m pip install -r backend\requirements.txt` and use that same interpreter for the backend.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd frontend && npm install && cd ..
./start-demo.sh
```

The app runs at **http://localhost:3000**, Django API at **http://127.0.0.1:8000/api/v1/health**.

When running without a backend, Next.js offers a read-only fallback catalogue and browser-local checkout preview. Backend connectivity is required for shared products, orders and inquiries to persist to SQLite.

## Presentation routes

| Destination | URL | Capability |
|---|---|---|
| Homepage | `/` | Figma-inspired editorial storefront |
| All jewellery | `/products` | Product cards, filtering, sorting, wishlist |
| Ring PDP | `/product/kiss-oval-ring` | Origin, metal, UK size, basket |
| Bag | `/bag` | Quantities, removal, stored selections |
| Checkout | `/checkout` | **Demo only**: no card data, no charge |
| Customer portal | `/account` | Example account email `olivia@example.com` |
| Bespoke form | `/custom-jewellery` | Guided options and enquiry storage |
| Concierge | `/concierge` | Demo enquiry storage |
| Ring builder | `/ring-builder` | UI concept preview |
| Benavi | `/benavi` | Collection concept preview |
| Admin login screen | `/admin/login` | Decorative/demo-only sign-in |
| Unified admin | `/admin` | Dashboard, products, orders, production, enquiries, pricing preview |
| Workshop ERP | `/erp` | Dark Figma ERP dashboard, demo module navigation |

## Resetting the demonstration database

Stop Django, run `python reset-demo-data.py`, and restart. This restores the 12 products, 5 fictional orders and 3 fictional enquiries from the bundled pristine seed file. Browser-only preview data can be cleared using browser site data or LocalStorage.

## Seed data

- `database/demo.sqlite3` — included database: 12 jewellery products, 5 fabricated example orders, 3 fabricated enquiries.
- `database/schema.sql` — table definitions.
- `database/products.json` — a readable catalogue seed.
- `frontend/public/images` — local **illustrative jewellery SVG artwork**; not original Figma photography.

The PDF describes a **198-product clean-slate production seed**. This client demo intentionally includes 12 **illustrative** SKUs instead. Add more genuine product assets and data before client sign-off.

## Key business-rule approximations

- GBP is the authoritative sample charge currency; EUR/USD/NOK conversion is **illustrative only**.
- Checkout reads stored GBP prices; `WELCOME10` demonstrates a single 10% offer (no stacking).
- If sufficient per-product stock exists, the demo order is marked **in-stock, 10-day ETA**; otherwise, allowed SKUs become **made-to-order, 21–28 day ETA**.
- Demo checkout creates a labelled **simulated paid order**, without Stripe or any real settlement.
- Cancellation blocks dispatched orders; MTO after casting requires review. These are simplified approximations, not production-refund implementations.
- VAT is 0% in the demo. No misleading “incl. VAT” label is displayed.
- Bank transfer is disabled. External mail, payment methods, CAD, staff OTP, true role access, webhook verification, fraud checks and regulatory logic are NOT implemented.

## Safety and access

**NEVER use this demonstration backend in public production.** Admin routes are deliberately not protected by production authentication/OTP/IP policies; the customer portal is an illustrative email-based preview, not secure identity verification. A public demo deployment can be modified by anyone who finds its API URL. Use only the bundled fictional data; never enter customer PII or real payment information.

## Optional Render hosting — temporary demo only

This project uses its bundled SQLite database; it does not need Redis or a separate managed database. A Render persistent disk is required to keep changes after restarts. SQLite should run as a single Render instance.

1. In Render, create a **Web Service** from this GitHub repository. Leave **Root Directory** blank so the service can access `backend` and `database`.
2. Select the Python runtime.
3. Use build command `pip install -r backend/requirements-render.txt`.
4. Use start command `cd backend && gunicorn detara_demo.wsgi:application --bind 0.0.0.0:$PORT --workers 1`.
5. Add a persistent disk mounted at `/var/data`.
6. Add these environment variables, substituting your actual Render hostname and Vercel site origin:

   | Key | Value |
   |---|---|
   | `DJANGO_SECRET_KEY` | A new, randomly generated secret |
   | `DEMO_DEBUG` | `0` |
   | `ALLOWED_HOSTS` | Your Render hostname only, e.g. `detara-api.onrender.com` |
   | `CORS_ALLOWED_ORIGINS` | Your Vercel origin, e.g. `https://detara-client.vercel.app` |
   | `DEMO_DB_PATH` | `/var/data/demo.sqlite3` |

   Render provides `PORT` automatically. Do not set it yourself. Keep one service instance; SQLite is not suitable for multiple instances.
7. Set the Render health check path to `/api/v1/health`, deploy, and copy the service's HTTPS URL.
8. In Vercel, add `NEXT_PUBLIC_API_URL` with that Render URL (no `/api/v1` suffix), then redeploy.

The persistent disk must be available on your Render plan. Without it, SQLite changes can be lost when the service restarts or is redeployed. This setup remains an insecure demo and is not suitable for production.

For production, build against your existing Django ERP with server-side RBAC, TOTP, strict owner isolation, verified Stripe webhooks, GDPR controls, proper PostgreSQL 16 models, tests and audit logs — per the attached master specification.

## Figma fidelity disclosure

The layout, typography direction, page hierarchy, palette, density and content organization are based on actual connected Figma frames. **Exact Figma product photography and model images were not embedded**: network asset export could not be completed in the creation environment. Local original illustrative SVG assets are included so the demo works even without external image services. Replace them with authorized Figma exports for pixel-level visual parity. This ZIP is a working **MVP prototype**, not a pixel-perfect copy of every Figma artboard.

See `docs/FEATURE_STATUS.md`, `docs/API.md`, `docs/FIGMA_MAPPING.md` and `docs/CLIENT_WALKTHROUGH.md`.
