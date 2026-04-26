# API Reference — AI Requirements Engineering System

Base URL: `http://localhost:5000`

---

## POST `/api/analyze`

Submit a natural language requirement for AI processing. Returns a structured requirement with a JML formal specification.

### Request

```http
POST /api/analyze
Content-Type: application/json
```

```json
{
  "message": "Users must be able to reset their password via email verification"
}
```

### Validation Rules

| Field | Rule |
|-------|------|
| `message` | Required, non-empty string |
| `message` | Max 2000 characters |

### Success Response `200`

```json
{
  "success": true,
  "data": {
    "title": "Password Reset via Email Verification",
    "description": "Users must be able to initiate a password reset flow by providing their registered email address. The system will send a time-limited verification link.",
    "type": "Feature",
    "priority": "P1",
    "module": "Authentication",
    "actor": "User",
    "formalization": "/*@\n  @ requires user != null && user.email != null;\n  @ ensures \\old(user.password) != user.password ==> emailSent == true;\n  @ invariant resetToken.expiresAt > System.currentTimeMillis();\n  @ assignable user.password, resetToken;\n  @*/\nresetPassword(User user, String token, String newPassword)",
    "acceptance_criteria": [
      "User receives an email within 60 seconds of requesting reset",
      "Reset link expires after 30 minutes",
      "Old password cannot be reused",
      "User is logged out of all sessions after reset"
    ],
    "dependencies": [
      "Email service integration",
      "Session management module"
    ]
  }
}
```

### Error Responses

| Status | `error` key | Cause |
|--------|-------------|-------|
| `400` | `missing_field` | `message` field absent in body |
| `400` | `empty_message` | `message` is blank |
| `400` | `message_too_long` | Exceeds 2000 characters |
| `500` | `api_key_missing` | `API_KEY` not set in `.env` |
| `500` | `timeout` | AI request exceeded `AI_TIMEOUT` seconds |
| `500` | `auth_failed` | API key rejected (HTTP 401) |
| `500` | `rate_limited` | Too many requests (HTTP 429) |
| `500` | `connection_failed` | Cannot reach AI service |
| `500` | `parse_error` | AI returned malformed JSON |
| `500` | `invalid_response` | Unexpected AI response structure |

---

## GET `/api/requirements`

Returns all stored requirements. Supports optional query parameter filtering.

### Query Parameters

| Param | Type | Description |
|-------|------|-------------|
| `priority` | `P0` \| `P1` \| `P2` | Exact match on priority |
| `type` | `Feature` \| `Bug` \| `Enhancement` | Exact match on type |
| `status` | `Pending` \| `Approved` \| `In Review` | Exact match on status |
| `search` | string | Case-insensitive substring match on title, description, module |

Filters are **chainable** — all active filters are applied with AND logic.

### Examples

```
GET /api/requirements
GET /api/requirements?priority=P0
GET /api/requirements?type=Feature&status=Pending
GET /api/requirements?search=login
GET /api/requirements?priority=P1&search=auth
```

### Success Response `200`

```json
{
  "success": true,
  "count": 2,
  "filters_applied": {
    "priority": "P1",
    "type": null,
    "status": null,
    "search": null
  },
  "data": [
    {
      "id": 3,
      "title": "Two-Factor Authentication",
      "description": "...",
      "type": "Feature",
      "priority": "P1",
      "module": "Authentication",
      "actor": "User",
      "status": "Pending",
      "formalization": "/*@ ... @*/",
      "acceptance_criteria": "...",
      "created_at": "2025-04-27T01:00:00",
      "updated_at": "2025-04-27T01:00:00"
    }
  ]
}
```

---

## GET `/api/requirements/<id>`

Fetch a single requirement by its integer ID.

### Success Response `200`

```json
{
  "success": true,
  "data": { ... }
}
```

### Error Response `404`

```json
{
  "success": false,
  "error": "Requirement not found"
}
```

---

## GET `/api/stats`

Returns aggregated counts broken down by priority, type, and status.

### Success Response `200`

```json
{
  "success": true,
  "stats": {
    "total": 12,
    "by_priority": { "P0": 2, "P1": 5, "P2": 5 },
    "by_type":     { "Feature": 8, "Bug": 2, "Enhancement": 2 },
    "by_status":   { "Pending": 9, "Approved": 2, "In Review": 1 }
  }
}
```

---

## GET `/health`

Simple health probe for monitoring or load balancers.

### Response `200`

```json
{
  "status": "ok",
  "service": "ai-requirements-backend"
}
```

---

## Global Error Responses

All unhandled errors return structured JSON (never raw HTML):

| Status | `error` key | Trigger |
|--------|-------------|---------|
| `404` | `not_found` | Unknown endpoint |
| `405` | `method_not_allowed` | Wrong HTTP method |
| `500` | `internal_server_error` | Unhandled server exception |
