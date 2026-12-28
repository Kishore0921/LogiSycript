# Security Policy

## Implemented Controls

- **Password Hashing**: `bcrypt` with cost factor 12 and password strength validation (`>= 8` chars, letters + numbers).
- **JWT & Refresh Token Rotation**: Short-lived access tokens (`type=access`) and SHA-256-hashed, revocable refresh tokens (`type=refresh`).
- **Authorization & User Isolation**: All user resources enforce `user_id == current_user.id` on the backend; admin endpoints enforce `require_role("institution_admin")`.
- **Security Headers & Rate Limiting**: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Strict-Transport-Security` (in production), and `slowapi` rate limits.
- **Webhook Verification**: Stripe (`Stripe-Signature`) and GitHub (`X-Hub-Signature-256` HMAC-SHA256) webhooks verify cryptographic signatures before processing.
- **Execution Isolation**: Submitted code is never executed in the FastAPI process; external Judge0 CE execution is opt-in.

## Secret Rotation & Git History Notice

During repository auditing, `.env` was found tracked in earlier commit `57b5fd9`. It has been removed from Git tracking (`git rm --cached .env`) and excluded via `.gitignore`. Before publishing this repository publicly:
1. Rotate any API keys or secrets that were previously present in `.env`.
2. Optionally purge `.env` from historical commits using `git filter-repo --path .env --invert-paths` (requires force-push authorization).
