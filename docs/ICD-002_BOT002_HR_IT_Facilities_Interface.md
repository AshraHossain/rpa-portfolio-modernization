# ICD-002: Interface Control Document
## BOT-002 ↔ HR API, IT ITSM API, Facilities API

| Field | Value |
|-------|-------|
| **Document ID** | ICD-002 |
| **Version** | 1.0 |
| **Date** | 2026-05-05 |
| **Consumer** | BOT-002 Employee Onboarding Service |

---

## 1. HR System API

### 1.1 Authentication
- **Method**: OAuth2 Client Credentials
- **Credentials**: `HR_CLIENT_ID`, `HR_CLIENT_SECRET` (env vars)
- **Scope**: `employees:write`

### 1.2 Endpoints

| Operation | Method | Path | Body | Response |
|-----------|--------|------|------|----------|
| Create employee profile | POST | `/api/v1/employees` | Employee payload | `201 { employee_id: "EMP-..." }` |
| Check existing employee | GET | `/api/v1/employees?email={email}` | — | `200 { count: N }` |

### 1.3 Employee Payload Schema

```json
{
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "jane.doe@acme.com",
  "department": "Engineering",
  "start_date": "2026-05-12",
  "employment_type": "full_time",
  "manager_id": "EMP-0042",
  "submitted_by": "BOT-002",
  "run_id": "uuid"
}
```

---

## 2. IT ITSM API

### 2.1 Authentication
- **Method**: API Key in header
- **Header**: `X-API-Key: {IT_ITSM_API_KEY}` (env var)

### 2.2 Endpoints

| Operation | Method | Path | Body | Response |
|-----------|--------|------|------|----------|
| Create onboarding ticket | POST | `/api/v1/tickets` | Ticket payload | `201 { ticket_id: "TKT-..." }` |
| Get ticket status | GET | `/api/v1/tickets/{ticket_id}` | — | `200 { status: "..." }` |

### 2.3 Ticket Payload

```json
{
  "category": "New Employee Setup",
  "priority": "Medium",
  "subject": "New hire setup - Jane Doe",
  "description": "Please provision laptop, email, and VPN for jane.doe@acme.com. Start date: 2026-05-12.",
  "requester": "bot-002@acme.com",
  "employee_id": "EMP-...",
  "due_date": "2026-05-11"
}
```

---

## 3. Facilities API

### 3.1 Authentication
- **Method**: OAuth2 Client Credentials
- **Credentials**: `FACILITIES_CLIENT_ID`, `FACILITIES_CLIENT_SECRET` (env vars)

### 3.2 Endpoints

| Operation | Method | Path | Body | Response |
|-----------|--------|------|------|----------|
| Request badge | POST | `/api/v1/badge-requests` | Badge request payload | `201 { request_id: "..." }` |

### 3.3 Badge Request Payload

```json
{
  "employee_id": "EMP-...",
  "full_name": "Jane Doe",
  "start_date": "2026-05-12",
  "access_level": "standard",
  "office_location": "HQ-Floor3",
  "submitted_by": "BOT-002"
}
```

---

## 4. Orchestration Contract

BOT-002 processes steps in order: HR → IT → Facilities. If HR fails, IT and Facilities are NOT attempted (employee must exist in HR first). If IT or Facilities fails, the run is marked `partial` and the failed step is flagged for manual follow-up — the employee is not left without an HR profile. Each step outcome is logged and written to `bot_run_records`.

## 5. Input Data Source

BOT-002 reads new hire records from the **HR system API** (not a file share). Endpoint: `GET /api/v1/employees?status=pending_onboarding&start_date={today}`. This replaces the legacy `\\fileserver\HR\new_hires_today.csv` dependency entirely.
