# ICD-001: Interface Control Document
## BOT-001 ↔ Supplier Portal API & ERP API

| Field | Value |
|-------|-------|
| **Document ID** | ICD-001 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Interfaces** | Supplier Portal REST API; ERP REST API |
| **Consumer** | BOT-001 Invoice Processor |

---

## 1. Supplier Portal API

### 1.1 Authentication
- **Method**: OAuth2 Client Credentials Flow
- **Token endpoint**: `POST {SUPPLIER_PORTAL_BASE_URL}/oauth/token`
- **Scopes**: `invoices:read`
- **Token lifetime**: 3600 seconds; bot SHALL refresh before expiry
- **Credentials source**: `SUPPLIER_PORTAL_CLIENT_ID`, `SUPPLIER_PORTAL_CLIENT_SECRET` (environment variables)

### 1.2 Endpoints Used

| Operation | Method | Path | Request | Response |
|-----------|--------|------|---------|----------|
| List pending invoices | GET | `/api/v1/invoices?status=pending&limit=100` | Bearer token | `200 { invoices: [...] }` |
| Get invoice detail | GET | `/api/v1/invoices/{invoice_id}` | Bearer token | `200 { invoice: {...} }` |
| Mark invoice downloaded | PATCH | `/api/v1/invoices/{invoice_id}` | `{"status": "processing"}` | `200` |

### 1.3 Invoice Object Schema

```json
{
  "invoice_id": "INV-2026-001234",
  "vendor_id": "VND-0099",
  "vendor_name": "Acme Supplies Ltd",
  "amount": 12500.00,
  "currency": "USD",
  "invoice_date": "2026-04-30",
  "due_date": "2026-05-30",
  "line_items": [
    { "description": "...", "quantity": 10, "unit_price": 1250.00 }
  ],
  "pdf_url": "https://supplier-portal.acme.com/invoices/INV-2026-001234.pdf"
}
```

### 1.4 Error Handling Contract

| HTTP Status | Bot Action |
|-------------|-----------|
| 200 | Process normally |
| 401 | Refresh token; retry once; if still 401 raise `AuthError` |
| 429 | Respect `Retry-After` header; exponential backoff |
| 5xx | Retry up to 3× with exponential backoff; if all fail raise `UpstreamError`; alert |

---

## 2. ERP API

### 2.1 Authentication
- **Method**: OAuth2 Client Credentials
- **Token endpoint**: `POST {ERP_BASE_URL}/oauth/token`
- **Scopes**: `invoices:write gl:read`
- **Credentials source**: `ERP_CLIENT_ID`, `ERP_CLIENT_SECRET` (environment variables)
- **TLS**: Full certificate verification required (`verify=True` — SSL cert renewed as Wave 0 action)

### 2.2 Endpoints Used

| Operation | Method | Path | Request Body | Response |
|-----------|--------|------|-------------|----------|
| Post invoice to ERP | POST | `/api/v1/invoices` | Invoice payload (see below) | `201 { erp_ref: "ERP-..." }` |
| Check duplicate | GET | `/api/v1/invoices?external_ref={invoice_id}` | — | `200 { count: N }` |

### 2.3 ERP Invoice Payload Schema

```json
{
  "external_ref": "INV-2026-001234",
  "vendor_id": "VND-0099",
  "amount": 12500.00,
  "currency": "USD",
  "invoice_date": "2026-04-30",
  "due_date": "2026-05-30",
  "gl_account": "5000",
  "submitted_by": "BOT-001",
  "run_id": "uuid-of-bot-run"
}
```

### 2.4 Idempotency

BOT-001 SHALL check for duplicate before posting: `GET /api/v1/invoices?external_ref={invoice_id}`. If count > 0, skip and log as `DUPLICATE_SKIP`. This prevents double-posting on retry.

### 2.5 Playwright Fallback (Documented Exception)

If `SUPPLIER_PORTAL_BASE_URL` returns HTTP 503 for > 5 minutes, BOT-001 MAY fall back to Playwright browser automation of the supplier portal web UI. This fallback:
- Is logged at WARN level with reason
- Generates an alert to operations
- Is subject to the same error handling and retry rules
- Is disabled by default (`ENABLE_UI_FALLBACK=false`)
