# Studio autodeploy validation

Disposable acceptance probe for LojasNova Studio's automatic IPv4 network repair and managed PostgreSQL provisioning. No application schema or migrations are required. The public response never includes the connection string, credentials, host or raw database exceptions.

## Studio configuration

- Python 3.12; start command `python main.py`; port `8000`.
- Managed PostgreSQL resource `primary`, injected as `DATABASE_URL`.
- Migrations disabled; health path `/health/ready` (or `/`).
- No custom build command or manual credentials.

## Acceptance

`GET /health/live` returns HTTP 200 when the server is running. `GET /` and `/health/ready` return HTTP 200 with `postgresql_verified: true` only after a real `SELECT 1` succeeds, or HTTP 503 otherwise. This tests connectivity and credentials, not full tenant isolation or PostgREST. Validate automatic network repair separately via host audit evidence. Deploy only after the host agent's automatic repair feature is installed and enabled.
