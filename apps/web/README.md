# GetMyBee Web App

Primary user-facing social media experience.

This folder is intentionally framework-neutral until the first product screen is specified. Recommended defaults:

- Next.js when server rendering, App Router, auth callbacks, and route handlers matter.
- Vite when the first release is a client-heavy SPA backed by the API gateway.

The app must not talk directly to service-owned databases. Use `services/api-gateway` or InsForge user-scoped SDK calls where the contract explicitly allows it.
