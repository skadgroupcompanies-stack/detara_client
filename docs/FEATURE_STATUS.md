# Feature readiness matrix

| Feature | Next.js + Django | Standalone preview | Production readiness |
|---|---|---|---|
| Figma-inspired homepage/PLP/PDP | Implemented layout | Implemented layout | Needs exact licensed Figma media review |
| Filters, search, sorting | Working | Working | Sample dataset only |
| Wishlist and cart | Browser LocalStorage | Browser LocalStorage | Not server-owned or customer-synced |
| Metal, diamond origin, UK ring size | UI selections captured | UI selections captured | Full variant matrix, availability and pricing rules missing |
| GBP/EUR/USD/NOK display | Demo fixed rates | GBP only | Needs live FX and audited snapshots |
| Checkout | Simulated API, SQLite order | Browser-only demo order | Real Stripe unavailable by design |
| Stock/MTO switch | Simplified transactional stock lock | Display only | Full production DAG missing |
| Customer portal | Email-based demo preview | Local browser orders | Not secure login; no real customer data |
| Order cancellation | Simplified demo rules | Basic demo rules | No real refund processor |
| Concierge and bespoke enquiry | Persist in SQLite when backend running | Browser local only | Secure uploads/email/approval absent |
| Admin products (create/price/stock) | SQLite CRUD | Local editing | Needs RBAC audit trail |
| Admin orders & production | SQLite status changes | Local status changes | Full 14-step ERP integration absent |
| Admin pricing | Educational numerical example | Static example | **NOT** production RP calculation |
| Unified admin 42 module navigation | UI / previews | UI / previews | Most advanced modules are visual-only |
| Real payments, notifications, external integrations | Disabled | Disabled | Not included |
| Authentication, TOTP, IP allow-list, PII isolation | **Not implemented** | Not implemented | Mandatory before public exposure |
| Actual Figma image assets | Local illustrative stand-ins | Local illustrative stand-ins | Must export and replace |

The standalone HTML preview is intended to be double-clicked for a client meeting. The running Next/Django build demonstrates actual database persistence for core endpoints. No production promises are made by the demo UI.
