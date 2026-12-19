# Sfera Authorization

## Purpose

This document defines the current business authorization model for Sfera.

Authorization answers:

> What may the authenticated user do?

Authentication remains responsible only for establishing the identity of the user.

## Initial Roles

The initial role set is intentionally small and may be refined as business requirements become explicit:

- `admin` — full system administration;
- `operator` — customers, organizations, orders and related documents;
- `metrologist` — verification and related metrology operations;
- `technician` — diagnostics and repair;
- `warehouse` — materials and warehouse operations.

Roles are persisted on the User domain entity and in the existing `users` persistence model.

## Authorization Principle

Authorization is enforced server-side.

Frontend visibility is not a security boundary.

The implemented flow is:

```text
Authenticated User
        ↓
Application Authorization Policy
        ↓
Application Use Case
        ↓
Domain
```

API dependencies provide the authenticated user and transport-level authentication/CSRF enforcement. Business authorization is not implemented as scattered role checks in routers or React components.

## Initial Responsibility Boundaries

| Role | Primary responsibility |
|---|---|
| `admin` | Full system administration |
| `operator` | Customers, organizations, orders, documents |
| `metrologist` | Verification and metrology operations |
| `technician` | Diagnostics and repair |
| `warehouse` | Materials and warehouse operations |

The matrix above describes responsibilities rather than granting every individual endpoint. Exact permissions are introduced from concrete application use cases.

## Implemented Use-Case Authorization

### Order

The following Order application use cases require one of:

- `operator`;
- `admin`.

Implemented use cases:

- `create`;
- `add_item`;
- `update`;
- `register`.

Authorization is performed in the Application layer through the shared authorization contract. State-changing API routes authenticate the user and require CSRF protection, then pass the authenticated user to the Application use case.

### Customer

The following Customer application use cases require one of:

- `operator`;
- `admin`.

Implemented use cases:

- `create`;
- `update`;
- `delete` / archive.

`delete` performs a soft delete through the Customer domain `archive()` behavior. Physical deletion is not performed.

Authorization is performed in the Application layer. State-changing API routes authenticate the user and require CSRF protection, then pass the authenticated user to the Application use case.

### Organization

The following Organization application use cases require one of:

- `operator`;
- `admin`.

Implemented use cases:

- `create`;
- `update`.

Authorization is performed in the Application layer. State-changing API routes authenticate the user and require CSRF protection, then pass the authenticated user to the Application use case.

### Instrument Type

The following InstrumentType application use cases require:

- `admin`.

Implemented use cases:

- `create`;
- `update`;
- `archive`;
- `restore`.

Read access to the instrument type directory remains available to authenticated application workflows. The directory management pages and edit routes are restricted to administrators in the frontend, while every state-changing Application use case independently enforces the `admin` role. API routes pass the authenticated user to the Application service and retain CSRF protection.

### Material

The following Material application use cases require one of:

- `warehouse`;
- `admin`.

Implemented use cases:

- `create`;
- `update`;
- `archive`;
- `restore`.

Authorization is performed in the Application layer. State-changing API routes pass the authenticated user to the Application use case and retain CSRF protection.

### Warehouse

Warehouse state-changing application use cases require one of:

- `warehouse`;
- `admin`.

The Warehouse authorization contract is implemented at the Application boundary for the currently migrated warehouse operations.

### Verification

The following Verification application use cases require one of:

- `metrologist`;
- `admin`.

Implemented use cases:

- `create`;
- `approve`;
- `reject`;
- `correct_decision` (correction of an already decided result with a mandatory reason).

Authorization is performed in the Application layer. Verification creation and state-changing API routes authenticate the user, retain CSRF protection, and pass the authenticated user to the Application use case.

### Diagnostic

The following Diagnostic application use cases require one of:

- `technician`;
- `admin`.

Implemented use cases:

- `create`;
- `complete`;
- `set_recommendation`.

Authorization is performed in the Application layer. State-changing API routes authenticate the user and pass that user to the Application use case while retaining CSRF protection.

### Repair

The following Repair application use cases require one of:

- `technician`;
- `admin`.

Implemented use cases:

- `create`;
- `start`;
- `complete`;
- `cancel`.

Authorization is performed in the Application layer. State-changing API routes authenticate the user and pass that user to the Application use case while retaining CSRF protection.

## Authorization Contract

The shared Application authorization contract is responsible for expressing role requirements for concrete use cases.

Role checks belong in Application use cases, not in API routers or frontend components.

New permissions must be introduced from an explicit business use case and covered by Application and API regression tests.

No permissions are currently introduced for unrelated use cases merely because they are state-changing.

## User Administration

The user administration application service and API currently support administrator-only user listing, creation, role changes, and account activation/deactivation.

Implemented use cases:
- list users, including inactive accounts;
- optionally include archived accounts when explicitly requested;
- create a user with a selected role;
- change an existing user's role;
- activate or deactivate non-archived accounts;
- archive an account without physical deletion;
- restore an archived account through a separate operation;
- generate a cryptographically secure temporary password;
- store only its password hash and require password change on first login;
- return the temporary password only in the creation response;
- return HTTP 409 when the username is already reserved, including by an archived account.

The Application layer enforces the `admin` role through the shared authorization contract. The API authenticates requests, retains CSRF protection for state-changing operations, and maps duplicate usernames to HTTP 409 and missing users to HTTP 404. Archived accounts cannot be activated or deactivated. Archive and restore are separate lifecycle operations; restoring an account only clears its archived state and does not automatically activate an inactive account. The service also prevents archiving, deactivating, or demoting the last active administrator. These operations lock user rows in a deterministic order inside the existing Unit of Work transaction before evaluating the active-administrator count, so concurrent administrator lifecycle changes are serialized. Attempts that would leave no active administrator return HTTP 409.

## Current Persistence

User roles are persisted as part of the existing `users` table.

No separate role or permission tables currently exist.

The role value object is part of the User domain model and is mapped by Infrastructure.

## Current Scope

Implemented:

- server-side authorization;
- User role value object;
- User role in the domain entity;
- User role persistence in the existing `users` table;
- authorization Application contract;
- authorization of Order creation, item addition, update and registration;
- authorization of Customer creation, update and deletion/archive;
- authorization of Organization creation and update;
- authorization of InstrumentType creation, update, archive and restore;
- authorization of Material creation, update, archive and restore;
- authorization of Warehouse state-changing operations covered by the current application contract;
- authorization of Verification creation, approval, rejection and decision correction;
- authorization of Diagnostic creation, completion and recommendation;
- authorization of Repair creation, start, completion and cancellation;
- API forwarding of authenticated users for implemented state-changing boundaries;
- API mapping of authorization failures to HTTP `403`;
- regression coverage for Application and API authorization boundaries.

Not yet introduced:

- database role tables;
- permission tables;
- per-endpoint permission registry;
- frontend authorization as a security mechanism;
- authorization rules for `Device`, `PriceList` or `Workflow` without an explicit business requirement.

Authorization will continue to be introduced incrementally from concrete application use cases.


## Future Direction: Operation-Level Permissions

The current authorization model uses a small set of persisted user roles and authorization checks for concrete Application use cases. It does not currently provide a general administrator-configurable permission matrix for every operation.

The future direction is to allow administrators to assign permissions to specific operations independently of job-title labels or UI locations. A user may receive access to different combinations of interfaces and operations. The exact permission model, assignment targets (users, groups, or both), data scopes, and administration UI remain open design questions.

Feature requirements must not hard-code provisional business examples such as "operator" and "manager" as permanent authorization boundaries. Until a more granular model is explicitly designed and implemented, each new use case must follow the current authorization contract and its server-side Application checks. Frontend visibility alone is never an authorization boundary.

The Arshin module requirements provide a concrete example of this future direction; see `docs/modules/arshin.md`.
