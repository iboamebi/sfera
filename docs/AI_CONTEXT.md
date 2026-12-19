# Sfera Project AI Context

## Назначение

Этот документ содержит изменяющееся техническое состояние проекта «Сфера», checkpoints и ближайшее направление работы.

Постоянные правила работы ИИ находятся в:

```text
docs/AI_WORKING_PROTOCOL.md
```

Нормативные архитектурные правила находятся в:

```text
docs/architecture/PROJECT_CONSTITUTION.md
```

## Проект

Сфера — информационная система сервисного центра и метрологической лаборатории.

Основные направления:

- учёт средств измерений;
- поверка;
- ремонт;
- диагностика;
- документы;
- склад;
- финансы;
- интеграция с ФГИС Аршин.

Repository:

```text
git@github.com:iboamebi/sfera.git
```

Working branch:

```text
develop
```

Base branch: `develop`.

Local root:

```text
~/sfera
```

## Architecture

Project architecture:

```text
DDD + Clean Architecture
```

Dependency direction:

```text
API
  ↓
Application
  ↓
Domain
  ↓
Repository Interface
  ↑
Infrastructure Repository
  ↓
Database
```

Legacy CRUD migration is complete and must not be reintroduced.

## Backend Current State

Backend migration to DDD/Clean Architecture:

```text
COMPLETE
```

Legacy CRUD:

```text
REMOVED
```

Authorization is implemented for concrete business use cases with a defined owner. Do not broaden authorization mechanically.

Current role ownership:

```text
Order
  → OPERATOR / ADMIN

Customer
  → OPERATOR / ADMIN

Organization
  → OPERATOR / ADMIN

Material
  → WAREHOUSE / ADMIN

Warehouse
  → WAREHOUSE / ADMIN

Verification
  → METROLOGIST / ADMIN

Diagnostic
  → TECHNICIAN / ADMIN

Repair
  → TECHNICIAN / ADMIN
```

Do not add authorization to `Device`, `InstrumentType`, `PriceList` or `Workflow` without an explicit business requirement.

Authorization contract:

```text
docs/architecture/AUTHORIZATION.md
```

Order read architecture:
- GET /orders/{id} uses dedicated OrderReadService.
- OrderReadRepository separated from command repository.
- Read model contract moved to domain layer.
- Infrastructure provides SQLAlchemy read implementation.

Warehouse stock read architecture:
- WarehouseStockReadService provides warehouse stock queries.
- WarehouseStockReadRepository separated from command repository.
- Warehouse stock read model moved to domain layer.
- Infrastructure provides SQLAlchemy read projection.
- GET /warehouse-stocks/warehouse/{warehouse_id} exposes read contract.

Warehouse stock read slice is complete:

- WarehouseStockReadService;
- WarehouseStockReadRepository;
- WarehouseStockReadData;
- SQLAlchemy read projection;
- GET /warehouse-stocks/warehouse/{warehouse_id};
- frontend warehouse stock page;
- route integration.

## Order Items Checkpoint

Order item persistence and read contract are complete:

```text
OrderModel.order_items
        ↓
OrderMapper.to_domain()
        ↓
Domain Order.items
        ↓
OrderRead.items
```

Frontend:

```text
OrderApiDto.items
        ↓
orderMapper
        ↓
OrderRead.items
        ↓
OrderItems
```

`OrderItems` contains presentation only.

Order read side is complete:
- OrderReadService
- OrderReadRepository
- OrderReadData
- OrderReadMapper
- frontend order item read contract synchronization

## Audit Trail Checkpoint

Audit Trail foundation and the first transactional integration slice are complete:

- `AuditOperation` and `AuditRecord` application contracts;
- audit repository contracts;
- SQLAlchemy audit repositories;
- `audit_operations` and `audit_records` persistence models;
- Alembic migrations;
- dependency injection;
- Verification create/start/approve/reject audit integration;
- Order registration audit integration (`order.registered`) using the same operation id as `OrderRegistered`;
- Repair completion audit integration (`repair.completed`) recording status/result changes;
- Diagnostic completion audit integration (`diagnostic.completed`) recording conclusion changes;
- shared SQLAlchemy session with the business mutation and `UnitOfWork`;
- automated audit/verification tests;
- PostgreSQL trigger enforcement preventing `UPDATE` and `DELETE` on `audit_records` through migration `9f2a6c4d8e10`;
- functional database check: `INSERT` allowed, `UPDATE` and `DELETE` blocked with SQLSTATE `55000`.

Current scope:

```text
Audit foundation:              COMPLETE
Persistence:                   COMPLETE
Verification integration:      COMPLETE
System-wide audit coverage:    IN PROGRESS
Audit read/query:              OPEN
DB append-only enforcement:    COMPLETE
```

## Frontend Current State

Frontend stack:

```text
React 19
TypeScript 7
Vite 8
React Router 8
TanStack Query 5
Axios
Material UI 9
React Hook Form
Zod
```

Architecture:

```text
feature-oriented
+ Feature-Sliced Design principles
```

Current protected routes are defined in `frontend/src/app/router.tsx`:

```text
/
/orders
/orders/new
/orders/:orderId
/customers
/customers/:customerId
/organizations
/organizations/:organizationId
/materials
/materials/:materialId
/verifications/:verificationId
/diagnostics/:diagnosticId
/repairs/:repairId
/price-lists/:priceListId
/instrument-types
/instrument-types/:instrumentTypeId
/warehouse-stocks/warehouse/:warehouseId
```

Public route:

```text
/login
```

## Completed Frontend Slices

### Orders

Complete current flows:

- orders list;
- loading/error/empty states;
- order creation;
- order detail;
- order items display;
- order registration;
- cache update after registration;
- customer selection.

### Customer

List/detail integration is implemented, including API/model boundary, query hooks and detail page.

### Organization

List/detail integration is implemented. The organization list is linked to detail.

### Material

List/detail integration is implemented. The material list is linked to detail.

### Verification

Backend lifecycle implementation separates registration and execution:

- create persists a verification in `CREATED`;
- explicit `StartVerification` moves it to `IN_PROGRESS`;
- `started_at` records the actual start time and remains null before start;
- create and start are separately audited in the same Unit of Work as their mutations;
- API read contract exposes `status`, `created_at`, `started_at`, and `decision_at`.

Frontend detail and lifecycle UI are implemented:

```text
API DTO → mapper → frontend model
  ↓
getVerification() → useVerification()
  ↓
VerificationPage
  ├── CREATED → start
  └── IN_PROGRESS → approve / reject
```

Lifecycle mutations use the backend start, approve and reject endpoints, invalidate the detail query after success, and display mutation errors. Actions are hidden for archived records and are conditional on lifecycle status.

### Diagnostic

Detail read slice is complete:

```text
API DTO → mapper → frontend model → getDiagnostic() → useDiagnostic() → DiagnosticPage
```

Route:

```text
/diagnostics/:diagnosticId
```

### Repair

Detail read slice is complete:

```text
API DTO → mapper → frontend model → getRepair() → useRepair() → RepairPage
```

Route:

```text
/repairs/:repairId
```

### PriceList

Detail read slice is complete:

```text
API DTO
  ↓
mapper
  ↓
frontend model
  ↓
getPriceList()
  ↓
usePriceList()
  ↓
PriceListPage
  ↓
/price-lists/:priceListId
```

No confirmed existing frontend source of `priceListId` was found for list→detail navigation, so no link was added.

### InstrumentType

List and detail read slices are complete.

Backend contract includes:

```text
GET /instrument-types/
GET /instrument-types/{instrument_type_id}
POST /instrument-types/
PUT /instrument-types/{instrument_type_id}
POST /instrument-types/{instrument_type_id}/archive
POST /instrument-types/{instrument_type_id}/restore
```

Frontend currently implements only read/list/detail. CRUD mutations remain intentionally absent.

## API Boundary Rule

Common frontend flow:

```text
FastAPI backend
      ↓
Axios API layer
      ↓
backend DTO
      ↓
mapper
      ↓
frontend model
      ↓
React Query hook
      ↓
Page / Feature UI
```

Backend `snake_case` must not leak into UI models. Example:

```text
instrument_id → instrumentId
measurement_type → measurementType
```

Generated TypeScript API client is not used.

## Authentication State

Authentication uses server-side sessions:

```text
Browser
  ↓
HttpOnly session cookie
  ↓
server-side auth_sessions
  ↓
SessionRepository
  ↓
PostgreSQL
```

Authentication and authorization remain separate concerns.

Authentication foundation includes User domain/repository, Argon2 password hashing, session domain/repository/persistence, login/current-user/logout API, HttpOnly cookie and CSRF protection.

The current authentication contract also includes:
- `must_change_password` persisted on User;
- `ChangePasswordApplicationService` verifies the current password and stores only an Argon2 hash;
- `POST /auth/change-password` is available to authenticated users and retains CSRF validation;
- login and `/auth/me` return `role` and `must_change_password`;
- all business routers, including read endpoints, require authentication and completion of the first-login password change;
- `/auth/login`, `/auth/me`, `/auth/change-password`, `/auth/logout`, and `/health` remain outside the first-login business-route gate.

Current active branch:

```text
develop
```

API contract documentation commit:

```text
f769417 docs: align authentication contract with implementation
```

Latest API test correction:

```text
83251a2 test: inspect FastAPI included routers for first-login gate
```

Local backend validation after that correction:
- 30 tests passed;
- Ruff check passed;
- formatting check passed.

Frontend first-login integration and user administration UI are implemented on this branch. The latest local `npm run typecheck` and `npm run build` passed after Order → Verification navigation was added; Vite emits a non-blocking large-chunk warning.

User administration backend currently supports:
- administrator-only user listing, including inactive accounts and optional archived accounts;
- administrator-only user creation with a selected role;
- administrator-only role changes;
- administrator-only activation/deactivation for non-archived accounts;
- cryptographically secure temporary password generation;
- Argon2 password hash storage and mandatory first-login password change;
- temporary password returned only in the creation response;
- duplicate username mapped to HTTP 409, including archived usernames;
- missing target user mapped to HTTP 404 for role changes.

Frontend user administration UI is implemented on the active branch:
- list users, optionally including archived accounts;
- create users with a selected role;
- display and copy the temporary password from the creation response, with an explicit hide action;
- change roles;
- activate/deactivate non-archived accounts;
- archive and restore accounts.

The existing `alex` account role was updated to ADMIN after inspecting its actual local database row.

Order → Verification navigation is implemented and locally validated on this branch. Backend read repository, read model, API schema/mapper, frontend DTO/model/mapper, and OrderItems links expose existing verifications for each order item. Focused backend mapper test passed (1 passed); scoped Ruff check passed; scoped format check passed; frontend `npm run typecheck` and `npm run build` passed. Vite reports only the non-blocking large-chunk warning (>500 kB). Full backend suite was not run as part of this checkpoint.

Contract:

```text
docs/architecture/AUTHENTICATION.md
```

## Production State

Production topology remains:

```text
ZeroTier client
    ↓
DNS: top.vlsfera.ru
    ↓
10.147.17.242:80
    ↓
nginx
    ├── React SPA
    │     /var/www/sfera
    │
    └── /api/*
          ↓
        127.0.0.1:8000
          ↓
        sfera-backend.service
          ↓
        PostgreSQL
```

Production frontend is built with Vite and served through nginx. Vite development server is not a production dependency.

## Validation Checkpoint

Latest frontend validation before the lifecycle error-state update:

```text
npm run typecheck — passed
npm run build     — passed
1276 modules transformed
```

Vite reports only a chunk-size warning (>500 kB). This is not a build failure. The lifecycle error-state update still requires local typecheck/build validation.

Backend validation at the latest architecture checkpoint:

```text
137 passed
1 warning
```

The Order domain-event foundation was separately validated with:

```text
3 passed
```

## Documentation State

Working protocol:

```text
docs/AI_WORKING_PROTOCOL.md
```

Volatile project state:

```text
docs/AI_CONTEXT.md
```

Frontend architecture:

```text
docs/FRONTEND_ARCHITECTURE.md
```

Architecture governance:

```text
docs/architecture/PROJECT_CONSTITUTION.md
docs/ARCHITECTURE.md
docs/MIGRATION_STATUS.md
docs/architecture/MIGRATION_MATRIX.md
docs/architecture/AUTHENTICATION.md
docs/architecture/AUTHORIZATION.md
```

Verification method registry:

```text
docs/metrology/VERIFICATION_METHODS.md
```

`PROJECT_CONSTITUTION.md` is normative and must not be changed as routine documentation.

## Next Direction

Current active work is first-login authentication and user administration. Sequence:

1. Frontend login/current-user integration, forced password-change screen, and protected route guard are implemented; local typecheck/build validation is the current step.
2. Validate the user administration API list/create slice locally.
3. Role change, activation/deactivation, archive and restore Application/API slices are implemented on the active branch; locally validate the user administration test slice and scoped lint/format checks.
4. User administration frontend UI and API integration are implemented; run local typecheck/build and review the UI behavior.
5. The existing `alex` role update was completed locally after inspecting the actual database row.
6. Complete Order → Verification navigation using the confirmed order-item/verification relationship, then run local backend and frontend validation.

The metrology methodology consolidation direction below remains valid but is not the active implementation stage.

The current frontend phase has completed a broad sequence of read/list/detail slices.

The backend DDD/Clean Architecture migration is complete. Verification registration and execution are distinct application use cases. The Verification lifecycle is:

```text
CREATED → IN_PROGRESS → DECIDED
                         ├── SUITABLE
                         └── UNSUITABLE
```

The current metrology stage is to consolidate verification methodology knowledge before introducing methodology-specific execution models:

- maintain the verification methods registry;
- accumulate and analyze real verification methods;
- record completeness and unresolved normative questions explicitly;
- keep Method / MethodVersion / MethodVariant distinct from Verification;
- audit the Verification domain/application/infrastructure model against the documented lifecycle and invariants.

Do not:

- add CRUD mechanically;
- invent list→detail links without a confirmed ID source;
- add authorization without an explicit business owner/requirement;
- reintroduce legacy CRUD architecture;
- follow an obsolete roadmap without checking current code;
- implement a universal verification engine;
- introduce universal measurement or uncertainty models before method analysis requires them;
- encode incomplete verification methods as finalized normative rules;
- implement methodology-specific persistence/UI prematurely.

## Order Lifecycle Audit Checkpoint

Дата: 2026-08-23

Проведён аудит Order lifecycle без изменения кода.

Документ:

```text
docs/architecture/ORDER_LIFECYCLE_AUDIT.md
```

Основные выводы:

- Order lifecycle сейчас реализован до состояния REGISTERED.
- Реализованы:
  - create;
  - add_item;
  - update;
  - register.

- Не реализованы переходы:
  - REGISTERED → IN_WORK;
  - IN_WORK → WAITING;
  - WAITING → COMPLETED;
  - COMPLETED → ISSUED;
  - ISSUED → CLOSED.

Аудит связей:

OrderItem является центром исполнения работ:

OrderItem
 ├── Repair
 ├── Diagnostic
 └── WorkflowInstance

Verification является отдельным результатом поверки и не имеет подтверждённой orchestration-связи с OrderItem.

Workflow domain существует:
- Workflow;
- WorkflowInstance;
- WorkflowApplicationService.

Но интеграция с бизнес-сценариями отсутствует.

## DDD Events Foundation Checkpoint

Статус: COMPLETE

Реализовано:

- `AggregateRoot` с накоплением domain events;
- `DomainEvent` с `event_id`, `occurred_at` и опциональным `operation_id`;
- `OrderRegistered` domain event;
- `Order.register()` создаёт `OrderRegistered`;
- `UnitOfWork` регистрирует aggregate для последующего сбора событий;
- `SqlAlchemyUnitOfWork` после успешного commit собирает события и передаёт их в `EventDispatcher`;
- `operation_id` из `OperationContext` переносится в domain event;
- `EventDispatcher` выполняет зарегистрированные handlers.

Текущая реализация связывает операцию и domain event на границе UnitOfWork.

## Recovery Checkpoint

After a pause:

1. read `docs/AI_WORKING_PROTOCOL.md`;
2. read `docs/AI_CONTEXT.md`;
3. read relevant architecture/security documents;
4. verify current `develop` and latest commits;
5. audit backend/frontend state;
6. select the next independent user scenario;
7. work one file/small step at a time and validate before continuing.


## Audit Trail — Repair completion checkpoint

- Added transactional audit persistence for `RepairApplicationService.complete`.
- Stable action: `repair.completed`; entity type: `repair`.
- Captures status and result old/new values; actor and initiator are the authenticated user.
- Audit repositories are injected through the existing dependency provider and share the Unit of Work session boundary.
- Added focused Application tests for successful audit persistence and unauthorized access.
- Remaining Repair operations (create/start/cancel) are not yet audited.
- Local validation is pending for this slice.


## Audit Trail — Diagnostic completion checkpoint

- Added transactional audit persistence for `DiagnosticApplicationService.complete`.
- Stable action: `diagnostic.completed`; entity type: `diagnostic`.
- Captures conclusion old/new values; actor and initiator are the authenticated user.
- Audit repositories are injected through the existing dependency provider and share the Unit of Work session boundary.
- Added focused Application tests for successful audit persistence and unauthorized access.
- Diagnostic creation and recommendation changes remain outside this slice pending separate business-significance review.
- Repair completion audit was locally validated: 2 focused tests passed; Ruff check and format check passed.
- Diagnostic completion local validation is pending.


## Business model checkpoint — Customer / Site / Order grouping (2026-11-04)

- Confirmed: Site belongs to Customer, not to payer Organization.
- If the Customer has one legal entity, its Organization may also act as the customer-facing contracting party; with multiple legal entities, Customer is the shared client identity and Organizations are separate legal entities selectable per transaction. Customer and Organization remain distinct data-model entities.
- Customer may own multiple Sites; each Site groups concrete instrument instances.
- One Order may include a subset of a Site's instruments and instruments from multiple Sites.
- Readiness/release is evaluated per Site within the specific Order using only that Order's OrderItems. Instruments assigned to the Site but absent from the Order are outside this Order's scope and do not block release.
- Different Site groups in one Order may be released independently when their included instruments are ready.
- Verification queue is a separate production-planning concept. It may group work across orders/Sites, but it does not change ownership, Order membership, Verification facts or Site release readiness.
- Current code mismatch: Site requires organization_id; Instrument.site_id exists but is absent from Device Domain/mapper/commands/API; Verification is linked to OrderItem; no dedicated verification queue use case/entity was found.
- Updated business model: docs/architecture/CUSTOMER_ORGANIZATION_SITE_MODEL.md.
- Detailed source audit: Checkpoint 14 in docs/architecture/LEGACY_FUNCTIONALITY_AUDIT.md.
- No application code or database schema changed in this checkpoint.



## Customer / Organization / Site dependency checkpoint (2026-11-04)

Current source inspected at HEAD `a376aac`; detailed findings are in Checkpoint 15 of `docs/architecture/LEGACY_FUNCTIONALITY_AUDIT.md`.

- Customer still requires one Organization through Domain, Application, ORM, API and frontend. The `customer_organizations` table/ORM relationship exists and is backfilled, but the active Customer workflow does not use it.
- Site is still Organization-owned through Domain, command, Application, repository, mapper, ORM and API; frontend Site management does not exist.
- Instrument ORM has nullable `site_id`, but Device Domain/mapper/commands/API/frontend omit it. Instrument has no direct `customer_id` in the inspected ORM model, so ownership of instruments without a Site is not represented.
- Order still requires `organization_id`; OrderApplicationService copies it from Customer. Order also has optional `site_id`, distinct from Instrument.site_id.
- The existing migrations do not safely establish Customer ownership for Sites. Deriving Customer from Site.organization_id is ambiguous if multiple Customers share one Organization.
- No local/production database inventory or applied migration revision has been inspected. Do not write a destructive or data migration before this inventory.
- Next: complete reference inventory, then inspect local database rows/revision and define a data-preserving transition. No code/schema change in this checkpoint.


## Site ownership transition checkpoint — 2026-11-05

- Site now belongs to Customer through Domain, command, Application, repository, mapper, ORM and API.
- The Site list endpoint by owner is now `GET /sites/customer/{customer_id}`; create/read schemas expose `customer_id`.
- Customer has the inverse ORM `sites` relationship; Organization no longer has a Site relationship.
- Alembic revision `9f2a6c4d8e13` replaces `sites.organization_id` with required `sites.customer_id`.
- The migration aborts when Site rows exist, because Organization → Customer cannot be inferred safely. Last supplied database inventory reported 0 Sites.
- `Order.site_id` and `Instrument.site_id` remain nullable and unchanged.
- Backend Site API, Application, Repository and Mapper tests were updated for Customer ownership.


## Customer / Organization / Site Model Checkpoint — 2026-11-05

Business decisions:
- Customer is an independent customer context and does not own or contain a list of Organizations.
- Organization is an independent legal-entity record. Its legal requisites must be preserved.
- No permanent Customer–Organization association is maintained. Existing `customer_organizations` rows are not trusted business relationships and are not migrated.
- During order work, the operator will be able to select the relevant Organization and Site context. The interface assists with search and selection; it must not infer or create permanent Customer–Organization links. Exact order-context persistence and Organization cardinality are a separate implementation decision.
- Site belongs to Customer. A Customer may have multiple Sites.
- Instrument belongs directly to Customer; `site_id` is optional. If assigned, Site and Instrument must belong to the same Customer. Direct `Instrument.customer_id` ownership and its validation are a subsequent implementation stage.
- Site is a location/grouping and instrument-discovery aid, not a required production step. An Instrument without Site remains usable in orders and all production operations.
- Order belongs to Customer. Site selection in order workflows is used to find and select instruments; it does not change an Instrument's permanent Site assignment.

Implementation stage 1 is the removal of the obsolete Customer–Organization association from ORM, DI, Application, API and migrations while preserving Organization records and requisites. Follow-up stages cover Instrument ownership, order context, Site-based instrument discovery and controlled Site reassignment history.


## Initial business-data reset checkpoint — 2026-11-05

- User explicitly approved a one-time clean-slate reset: preserve all Organization rows and their legal requisites unchanged; preserve the existing `alex` user with `admin` role; no other user accounts are expected.
- Alembic revision `a6c8e1f3b520` clears existing Customer, Site, Instrument, Order/OrderItem, Verification, Repair, Diagnostic, Workflow execution, document, Arshin export, warehouse, stock/movement, price-list, methodology, instrument-type and other master/reference rows.
- The migration also clears legacy audit history and all authentication sessions. Existing sessions are invalidated; alex must sign in again. The alex user row, password hash, role, active/password-change flags, organization reference and RBAC assignments are preserved unchanged.
- Roles, permissions and role-permission definitions are retained as system authorization configuration. Only user-role assignments for users other than alex are removed.
- Organizations are not updated, deleted, recreated or re-linked. The migration aborts unless exactly one `users` row exists with `username='alex'` and `role='admin'`.
- The one-time migration uses PostgreSQL `TRUNCATE` for the pre-operational, untrusted audit rows; the row-level append-only trigger remains installed and enabled. This privileged migration-only reset does not change the normal Audit Trail rule. The user confirmed that no valid Verification history has yet been created.
- This reset does not reverse the agreed future Customer / Site / Instrument business model. It only removes existing records; future relationships will be entered by an operator or imported from XLS.
- The migration is intentionally irreversible. A database backup is required before applying it; restoring deleted rows requires restoring that backup, not Alembic downgrade.


## Order → Instrument creation and registration checkpoint — 2026-11-07

Frontend changes on `feat/user-first-login-password`:

- Device API/model contract carries required `customerId` and optional `siteId`.
- Device creation from the Order item form passes the Order's `customerId`.
- The Order item DeviceSelector filters instruments to the current Order's Customer, then optionally by InstrumentType.
- A newly created Device is selected in the Order item form after the create API call succeeds.
- Device creation API errors are now displayed inside the inline creation form instead of leaving the form open without feedback.
- Error-state UI change commit: `ad92bdb712850c9c54d39858b21d6a516665240c`.

User confirmed production browser smoke test on 2026-11-07:
- created an Instrument from the Order form;
- created and added the OrderItem;
- successfully registered the Order.

This confirms the inline Instrument creation → OrderItem addition → Order registration path. It does not yet confirm the selector's existing-instrument filtering behavior across two different Customers.

Next local validation:
- open an Order for a Customer with at least one existing Instrument and confirm that Instrument appears in the selector;
- confirm an Instrument owned by another Customer is absent.

Do not repeat the already successful create/add/register scenario unless a regression occurs.


Follow-up browser validation reported by the user on 2026-11-07:
- returning from the previous page works;
- reopening the same registered Order shows its OrderItem;
- the associated Instrument is displayed;
- the actions "Создать поверку" and "Редактировать карту СИ" are available;
- the Instrument card opens successfully.

This confirms persistence/readback of the registered OrderItem and Instrument after navigation, plus access to the Instrument card. It does not confirm the behavior of the DeviceSelector for instruments belonging to another Customer.

Next useful browser scenario: exercise "Создать поверку" for the registered OrderItem and verify that the created Verification is linked to that OrderItem. Do not repeat order creation/registration or Instrument card access checks.


## Verification creation UI review — 2026-11-07

User browser observations:
- Create Verification exposes verification type, free-text Methodology field, and "Сохранить поверку".
- Methodology field does not search or offer choices.
- User found multiple visible actions named "Зарегистрировать" and "Сохранить" and could not distinguish their purpose; exact screen placement needs a screenshot before changing labels/actions.

Source audit:
- OrderItems currently offers PRIMARY / PERIODIC / AFTER_REPAIR as three VerificationType values.
- `VerificationType` is a Domain value object with those three enum values.
- Create flow posts `order_item_id`, `verification_date`, `verification_type`, and optional free-text `methodology`.
- Successful create navigates to `/verifications/{id}`.
- The Verification detail page currently exposes the lifecycle action for CREATED as "Start verification" (English in source), and approve/reject actions for IN_PROGRESS. It does not expose a separate verification-registration command.
- Runtime Method / MethodVersion catalogue and search endpoint/UI are not present in the inspected frontend slice. `docs/metrology/VERIFICATION_METHODS.md` is a working analytical registry, not a runtime lookup API.

Regulatory terminology review:
- From 2025-03-01, current wording of Article 13(1) of Federal Law 102-FZ classifies verification before commissioning as primary and verification during operation, including after repair, as periodic.
- Minpromtorg recommendations dated 2025-03-31 clarify that post-repair verification during operation is periodic; where an existing method describes a primary-verification volume after repair, that volume may still be required, while the legal classification is periodic.
- Therefore AFTER_REPAIR should not be treated as a third peer legal verification type by default. It is better modeled as the reason/occasion (after repair) alongside the legal type (primary/periodic), with the method defining the required scope. Do not remove or migrate the enum until compatibility and historical-data implications are audited.

References reviewed:
- Federal Law 102-FZ Article 13: https://www.consultant.ru/document/cons_doc_LAW_77904/3bfb763ea01f7fc945dd7b589037fea5b6c90643/
- Minpromtorg letter/recommendations 31.03.2025 No. АГ-35953/10: https://base.garant.ru/411846506/

Open next steps:
- Clarify with a screenshot which exact page contains the "Зарегистрировать" and "Сохранить" buttons, then align labels with Order vs Verification lifecycle actions.
- Decide the domain split between legal verification type (PRIMARY/PERIODIC) and occasion/reason (e.g. AFTER_REPAIR), then audit API/DB/history compatibility before implementation.
- Define runtime Method/MethodVersion lookup contract before adding a searchable method selector; do not mistake the Markdown registry for a runtime catalogue.

## Order page layout checkpoint — 2026-11-07

User proposed improving page layout and button placement rather than changing button behavior or business semantics.

Source inspection confirmed the Order page composition:
- `OrderDetails` contains order summary, OrderItems, and per-item actions including Verification creation.
- `OrderActions` contains the separate Order registration mutation.
- `UpdateOrder` contains the form for planned issue date and comment.

Minimal frontend change in `frontend/src/pages/orders/OrderPage.tsx`:
- kept all existing actions, handlers, conditions, and mutations unchanged;
- visually separated Order registration into its own outlined card with a clear heading and explanatory text;
- placed planned issue date/comment editing into a separate outlined card with its own heading and explanation;
- increased vertical spacing between page sections.

Commit: `6a007025bf6ae5e597c73b1f2e14ca40fdc0a4e1`.

Local typecheck/build and browser review are still required before considering this layout adjustment complete.

## Order item Instrument card navigation checkpoint — 2026-11-07

- In `frontend/src/features/orders/ui/OrderItems.tsx`, the Instrument name is now an inline link when `instrumentId` exists.
- The link opens the same edit route as the former "Редактировать карту СИ" button: `/devices/{instrumentId}?edit=1&returnToOrder={orderId}`.
- The separate "Редактировать карту СИ" button was removed.
- When no Instrument is assigned, the displayed name remains non-clickable; the existing "Назначить СИ" action remains available.
- No navigation target, mutation, or business behavior was otherwise changed.
- Commit: `3744a18a1fae9709f776c68590cd315388c7534f`.
- Local typecheck/build and browser verification are pending.


## Instrument card link visual emphasis — 2026-11-07

- User confirmed the previous local typecheck, build, and browser checks passed: the Instrument name opens the card in edit mode, return navigation goes back to the same Order, and the separate edit button is absent.
- Updated the inline Instrument link in `frontend/src/features/orders/ui/OrderItems.tsx` to use the theme's `primary` color and semibold text, retaining hover underline. This follows the visual link treatment used for Order numbers in `OrderListItem`.
- Navigation behavior is unchanged.
- Commit: `f26987b851be1f16883dcca2a352f23baf72a3f4`.
- Local typecheck/build and browser confirmation of the visual emphasis are pending.

## Order items table layout checkpoint — 2026-11-07

- Refactored `frontend/src/features/orders/ui/OrderItems.tsx` from vertically stacked position blocks into a horizontally structured MUI table.
- Columns: position number, Instrument name, Instrument type, model, serial number, requested operations, and right-aligned actions.
- Instrument name remains a primary-colored link to the same Instrument edit route with return-to-Order navigation.
- Existing verification links are displayed beneath the Instrument name.
- Actions are grouped in the rightmost column; assignment, Verification creation, and operation editing forms expand beneath their corresponding table row.
- Existing mutation hooks, handlers, visibility conditions, payloads, and navigation targets were preserved; no backend/API/domain changes.
- The table has a minimum width and horizontal scrolling through MUI TableContainer for narrower viewports.
- Implementation commits:
  - `3676dfab7c61c4286f174bb681ec3ad58a6a2fb4` — table layout;
  - `79b5ff3f84fafd3045d38207b6f8e5078af6f1c3` — stable React fragment key.
- Local typecheck/build and browser review of table layout and expanded actions are pending.


## Order registration and parameter controls checkpoint — 2026-11-07

- The Order page now shows the separate registration card only while Order.status === NEW. After successful registration, the updated order cache causes the card to disappear; the status chip in OrderDetails remains the visible registration/status indicator.
- The planned issue date/comment form remains available as a separate section; its Save button is aligned to the left rather than stretching across the page.
- The Register button is also aligned to the left while the order is still NEW.
- No order lifecycle, update, registration mutation, or API behavior was changed.
- Local typecheck/build and browser verification are pending.

## Order comment inline editing checkpoint — 2026-11-07

- The Order card now displays the comment in read-only mode with a compact "Редактировать" action.
- Editing opens an inline multiline field with "Сохранить" and "Отмена"; successful save closes the editor and invalidates the Order detail query.
- The "Параметры заказа" form now contains only the planned issue date.
- Updating the planned issue date explicitly resubmits the current comment to preserve it because the existing backend update command accepts both fields as nullable values and does not distinguish omitted fields from explicit null.
- Comment editing reuses the existing Order PATCH API and `useUpdateOrder` mutation; no backend contract or persistence behavior was changed.
- The existing order update timestamp remains the only displayed timestamp. Per-comment author/time/reason metadata remains a deferred enhancement.
- Local frontend typecheck, build, and browser verification are pending.

## Order comment save API correction — 2026-11-07

- Fixed `PATCH /orders/{order_id}`: after `OrderApplicationService.update`, the API now reloads and returns the `OrderRead` read model through `OrderReadService`, consistent with other Order mutation endpoints. Previously it returned the domain `Order` directly despite declaring `response_model=OrderRead`, which could fail response validation (e.g. missing `customer_name`).
- Added a focused API router test asserting that update returns the read model.
- Corrected the Order page helper text to mention only the planned issue date; comment editing remains inline in OrderDetails.
- Backend test and local frontend/browser validation are pending.


## Order parameter save visibility checkpoint — 2026-11-07

- In `frontend/src/features/orders/update-order/ui/UpdateOrderForm.tsx`, the planned-issue-date form now renders its Save button only while React Hook Form reports `isDirty`.
- The form resets its baseline values when the Order's `plannedIssueAt` changes after a successful reload, so the Save button disappears after saving and also disappears if the user restores the original date.
- No API, backend, or business behavior changed.
- Implementation commit: `ad428dedf1b059e8fb92cd09037365e34d59268f`.
- Local typecheck/build and browser confirmation are pending.


## Order planned issue date editor placement checkpoint — 2026-11-07

- Removed the separate `Параметры заказа` card from `OrderPage`.
- Moved the existing planned-issue-date editor into the Order details card, in the same metadata section as the other order dates.
- The date picker label is now `Планируемая выдача`; its Save button remains conditional on form dirtiness and disappears when the value returns to its saved baseline.
- The existing update mutation, comment-preservation behavior, and API contract are unchanged.
- Implementation commits: `4b9512b`, `cb19fa6`, `1ee86bf`, `0da8dd0`.
- Local typecheck/build and browser review are pending.


## Order header and date metadata checkpoint — 2026-11-07

- Moved the customer name into the Order card header beneath the order number; the separate Customer row was removed.
- Replaced the separate Created, Received, and Updated metadata rows with a compact two-column date table.
- Kept the planned issue date editor and issued date display in the existing details section.
- Used the existing `OrderRead.customerName` field; removed the now-unnecessary customer detail query from OrderDetails.
- No API, backend, or business behavior changed.
- Implementation commit: `3f33f7116f6d2844ea93aa4b8b294e50bbb88fb6`.
- Local frontend typecheck, build, and browser review are pending.

## Order issued date table checkpoint — 2026-11-07

- Moved the existing `Выдан` date row into the same compact two-column metadata table as `Создан`, `Получен`, and `Изменён`.
- The displayed value still comes from `OrderRead.issuedAt`; no date formatting, lifecycle, API, or business behavior changed.
- Implementation commit: `82203d4cacb39c28d73f434e5afc7fe393e19556`.
- Local frontend typecheck, build, and browser review are pending.

## Application navigation and admin user access checkpoint — 2026-11-08

- Frontend previously exposed `/users` directly but had no shared application navigation; users had to know or remember the URL.
- Added `frontend/src/app/AppShell.tsx` as the minimal authenticated application shell.
- Main navigation now provides direct access to Orders, Customers, Organizations, Instruments, and Materials.
- Administrators additionally see a direct `Пользователи` navigation entry.
- The authenticated username is displayed in the application header.
- `RequireAuth` now supports an `adminOnly` guard and wraps authenticated pages in the application shell; the password-change page remains outside the shell.
- The `/users` route is now explicitly frontend-admin-only and redirects non-admin users to `/orders`. Backend authorization remains the security boundary.
- No backend/API/domain behavior was changed.
- Implementation commits:
  - `26d5d743eb5bba87a4596240fe176efb8edc1be8` — application navigation shell;
  - `7d3196e97c99f66ad1e17259ebc01506f728d171` — authenticated shell and admin guard;
  - `d1d4f7e49b0fd88de49203c8e8ed051d4e00208f` — admin-only Users route;
  - `98d17e3959e26b4a5bd654ff2aff7f937058b15f` — explicit ReactNode type.
- Local frontend typecheck, build, and browser review are required before considering this navigation stage complete.


## Last active administrator protection checkpoint — 2026-11-08

- Confirmed the user-administration backend previously allowed the last active administrator to be archived, deactivated, or demoted.
- Added an Application error for attempts that would leave zero active, non-archived administrators; the API maps it to HTTP 409.
- Added a UserRepository operation that loads all user rows with deterministic ordering and `SELECT FOR UPDATE`; the existing Unit of Work holds these locks through the state change and commit, serializing concurrent administrator lifecycle operations.
- Applied the guard to archive, deactivation, and role demotion. Inactive and archived administrators do not count as available administrators; promoting, activating, restoring, and non-admin lifecycle changes retain their existing behavior.
- Added Application regression tests for all three blocked operations, allowed archive when a second active administrator exists, and exclusion of inactive administrators; added API 409 mapping tests.
- Backend and frontend local validation have not yet been run for this checkpoint.


## User Authentication UI Checkpoint — 2026-11-08

Current branch: `feat/user-first-login-password`.

Verified from current source:

- Backend already exposes `POST /auth/logout`, revokes the current server-side session, and clears the authentication and CSRF cookies.
- Frontend previously displayed the username in `AppShell` but had no logout action.
- Added frontend logout API adapter and React Query mutation.
- Added **Выйти** action to the authenticated application header. On confirmed server logout, the frontend clears the query cache and navigates to `/login`; on failure, the user remains on the page and sees an error.
- Updated `docs/architecture/AUTHENTICATION.md` with the frontend logout flow.
- Last-active-administrator protection was already present in Application service and frontend UI before this checkpoint. Backend guards cover archive, deactivate, and demote; service tests cover the last-admin rejection and allow changes when another active admin exists. Do not duplicate this protection without finding a concrete gap.

GitHub commits for logout UI stage:

- `3a9b3747de80b2475e0391fcd65a4564652bb81c` — frontend logout API.
- `1db474cfba6662bfa0aa8c5834456ce55647fafa` — logout mutation.
- `788c87201bbf823e4c9339cb45a3e30ed27dd8b9` — logout action in AppShell.
- `d065655b5c33500007c71e38e87571ae8d041f4f` — authentication documentation.

The user reported **All Passed** for local frontend typecheck, production build, and deployment on 2026-11-08. The next independent feature is administrator-assisted password recovery, implemented in the checkpoint below.

Administrator-assisted password recovery has now been implemented; see the checkpoint below. Do not repeat the implementation. The next step is local backend/frontend validation followed by browser verification of password reset and password copying.


## Administrator password reset checkpoint — 2026-11-08

- Local validation for the logout UI stage was reported as **All Passed**.
- Current backend code confirmed that account creation already uses `secrets.token_urlsafe(18)`, Argon2 hashing, and a one-time `temporary_password` response; the existing `SessionRepository.revoke_all_for_user(user_id)` is the session invalidation contract.
- Added administrator-only reset of an existing active, non-archived user through `POST /users/{user_id}/reset-password`.
- Reset generates a new temporary password, stores only its Argon2 hash, sets `must_change_password = true`, and revokes all target-user sessions in the same Unit of Work. The temporary plaintext is returned only once.
- Added Application and API tests for authorization, inactive/missing users, password state, session revocation, and client-safe response.
- Frontend adds a per-user **Сбросить пароль** action; the returned temporary password is shown in the existing one-time credential notice.
- The password-copy handler now tries the selected-text fallback first because the browser clipboard action was previously reported to copy an unexpected value. Local browser verification is required to confirm the copy behavior.
- No migration is required.


## Backend test-fixture correction — 2026-11-08

- User ran the backend suite after the administrator password-reset implementation: **283 passed, 11 failed**.
- The 10 authentication Application failures were caused by three test-only `FakeUserRepository` classes not implementing the current abstract `get_all_for_update()` repository contract. Added the method to those fakes; production repository code was not changed.
- The remaining order API test directly invoked `update_order()` without supplying its `read_service` dependency, so FastAPI's `Depends` marker was treated as the service object. Updated the test to pass a small fake read service, matching the direct-call pattern already used by the register-order test.
- These are test fixture corrections only. Local backend test/lint validation is pending.


## Backend validation and Alembic lint cleanup — 2026-11-08

- User reran the complete backend suite after the test-fixture corrections: **294 passed**.
- Ruff identified pre-existing lint violations in three Alembic migration files: unused imports, import ordering, collections.abc usage, and Union annotations.
- Updated only migration metadata/import formatting; migration revision identifiers, dependency graph, and upgrade/downgrade operations are unchanged.
- Commits:
  - `a1c4ea1908c28cf258f1258537bb278d4780dd14`
  - `322fd19243328fe9da97056ba77a142c56e9066b`
  - `e823dc9b3fc47603da6c9061388672701ebf97d8`
- Local `ruff check .` and `ruff format --check .` must be rerun after synchronizing these changes. Backend pytest is already green; do not repeat it unless a later change affects runtime behavior.


## Alembic lint follow-up — 2026-11-08

- The first Ruff cleanup pass did not fully resolve import-order findings and exposed additional legacy violations in two adjacent migrations.
- Normalized five migration files: `071a88b4b6da`, `4c9e2a7b1d60`, `4d7a9c2e1f30`, `7c2f1a9e4b60`, and `8a4d2f6b1c90`.
- Changes are limited to imports and equivalent type annotations (`tuple` for the migration `down_revision` sequence type); migration identifiers, dependency values, and upgrade/downgrade operations are unchanged.
- Commits: `0d69e77333efaf73acbdce68bb0de91b70488eec`, `445cc81be90f8fae6f3e314123d6a26c2c504b9c`, `c136b003a3db5c8ffdec109d0804ee9ab2e8b37f`, `913eece3392038fcfc379495fb93c27caaeea8e6`, `a105b0700397c2292cb1f2c7e717c05e98b38f51`.
- User's latest local run also reported 26 files not matching Ruff formatting. Do not mass-format unrelated files blindly; collect the exact file list and compare against the feature diff before deciding whether a separate repository-wide formatting cleanup is appropriate.
- Next local validation: `ruff check .`; then identify the 26 formatting paths with `ruff format --check .` output. Backend pytest already passed (294 tests).


## Ruff lint follow-up — 2026-11-08

- After the previous migration cleanup, the user's next `ruff check .` run exposed remaining style-only findings in adjacent Alembic migrations and the existing Device/Order API routers.
- Normalized import grouping/order, replaced legacy `typing.Union` annotations with `|`, and wrapped two overlong Device-router exception lines.
- No migration revision IDs, `down_revision` values, migration operations, API routes, request/response contracts, or runtime behavior were changed.
- Local `ruff check .` must be rerun after synchronizing these changes.
- The user's `ruff format --check .` still reports 24 files requiring formatting. Do not mass-format them without reviewing the exact file list and separating unrelated formatting debt from the current feature.


## Ruff cleanup continuation — 2026-11-08

- The next local `ruff check .` run reported 31 findings across Alembic migration metadata, existing Application services, API routers, ORM/domain imports, and tests.
- Corrected the two undefined annotation names left by the previous cleanup (`Union` / `Sequence`), normalized migration import groups and tuple metadata annotations, and addressed remaining import-order, unused-import, and line-length findings.
- User-administration service changes are formatting-only; last-active-administrator conditions and password-reset behavior are unchanged.
- Device/Order application, authentication services, Customer/Organization models, and tests received import/format-only edits; no business logic or API contracts changed.
- The branch contains 22 style-fix commits after `4b7cdbd465064ba4f8d8ecd9590d3f1d750e8642`. Local Ruff validation is still required; do not consider lint clean until `ruff check .` passes.
- Repository-wide `ruff format --check .` previously reported 24 files needing formatting. The exact file list is still needed before deciding whether those formatting changes are related to the current feature or constitute a separate cleanup.
- Backend pytest previously passed (294 tests); rerun it only if the final Ruff edits are found to affect runtime behavior.

## Ruff lint follow-up — 2026-11-08 (continued)

- The latest local run narrowed Ruff lint from 31 findings to 10: import ordering in seven Alembic migrations, two undefined `Union` annotations, and one overlong condition in the user-administration Application service.
- Corrected the Alembic import grouping, changed the remaining `Union` annotation to the equivalent `|` form, and wrapped the active-administrator condition.
- No migration revision/dependency metadata, migration operations, or business behavior changed.
- Local `ruff check .` must be rerun after pulling these commits.
- The latest format check lists 20 files requiring Ruff formatting. This remains separate from lint; inspect/format only after confirming the current lint result.

## Ruff import-grouping correction — 2026-11-08

- The user's follow-up lint run narrowed the remaining findings to seven `I001` import-grouping errors in Alembic migrations.
- Inspected the actual backend Ruff configuration: import sorting (`I`) is enabled. The migration directory's `alembic` module is classified separately from third-party SQLAlchemy imports, so the required ordering includes a blank line before `from alembic import op`.
- Applied that grouping to the affected migrations and removed the extra blank line before the revision metadata comment in the single-import migration.
- Migration revision IDs, dependency values, and operations are unchanged. A fresh local `ruff check .` is still required; no lint pass is claimed yet.


## Ruff import-order final correction — 2026-11-08

- The user's latest local `ruff check .` run narrowed the remaining findings to two `I001` errors in migrations `8d4f6a1b2c30` and `f3a8c1d9e720`.
- Read both current files from the feature branch and applied Ruff's exact ordering: standard-library imports, SQLAlchemy imports (including `sqlalchemy.dialects`), then a separate `alembic` import group.
- Only import ordering changed; migration identifiers, dependencies, and operations remain unchanged.
- Local `ruff check .` must be rerun after pulling the two fixes. Formatting remains a separate, not-yet-approved cleanup.


## Ruff migration import layout — 2026-11-08 (follow-up)

- The user's rerun still reported two `I001` findings in migrations `8d4f6a1b2c30` and `f3a8c1d9e720`.
- Re-read the exact current files and followed Ruff's diagnostic: removed the blank line between `from alembic import op` and the Alembic revision-identifiers comment. The import groups themselves remain ordered as Ruff specifies.
- Only whitespace/comment grouping changed; migration metadata and operations are untouched.
- Commits: `ccb571c3d8aded1b02ef37d80b8d2e558229da16`, `daa054698fd489e393ff9632ea25640743d37727`.
- Local `ruff check .` must be rerun. No clean result is claimed.


## Ruff Alembic comment-spacing correction — 2026-11-08

- The user's latest local Ruff output explicitly showed the required layout: one blank line after `from alembic import op` and before the Alembic revision-identifiers comment.
- Restored that blank line in migrations `8d4f6a1b2c30` and `f3a8c1d9e720`. This supersedes the immediately preceding checkpoint's statement that the blank line should be removed.
- Only whitespace changed; migration identifiers, dependencies, and operations are unchanged.
- Commits: `68529487eafec27e594a767c1e7da1a342923deb`, `2d6a30400d80f5c1357c2f668ac626e8d6d8cd49`.
- Local `ruff check .` must be rerun after pulling. No lint pass is claimed yet.


## Ruff validation checkpoint — 2026-11-08

- User confirmed the full backend `ruff check .` run passes with **All checks passed**.
- The subsequent `ruff format --check .` reports 15 files requiring formatting (507 files already formatted).
- Compared the reported paths against the feature branch diff from baseline commit `4b7cdbd465064ba4f8d8ecd9590d3f1d750e8642`. All 15 formatter findings are pre-existing formatting debt; none of the reported formatting hunks was introduced by the current user-administration/password-reset work.
- No repository-wide or unrelated formatting changes were made. The 15 files are deferred as a separate cleanup task.
- Ruff lint is locally validated clean. Ruff formatting check remains non-clean due to the 15 pre-existing files; this is explicitly not a regression from the current branch changes.
- Next: continue with frontend local typecheck/build, then deployment and browser verification of administrator password reset, especially exact password copying and forced first-login password change.


## Frontend validation checkpoint — 2026-11-08

- User ran frontend validation after synchronizing the current branch:
  - `npm run typecheck` — passed;
  - `npm run build` — passed.
- Vite production build transformed 1306 modules and completed successfully.
- Vite emitted the existing non-blocking warning that the main minified chunk exceeds 500 kB; no build or type errors occurred.
- Next: deploy the validated frontend with the existing production deployment script, then browser-verify administrator password reset and exact temporary-password copying.


## Password reset frontend deployment — 2026-11-08

- User synchronized the feature branch with `develop`; the fast-forward pull completed successfully.
- Production frontend deployment completed successfully through `frontend/scripts/deploy-production.sh`.
- Deployment output confirms frontend typecheck, production build, copy to `/var/www/sfera`, ownership correction, and directory/file permission correction all completed.
- Vite transformed 1306 modules. The only build warning is the existing non-blocking chunk-size warning (>500 kB).
- Browser validation by the user passed for the administrator password-reset interface:
  - reset action visibility for an active, non-archived target user;
  - confirmation prompt;
  - one-time temporary password display;
  - copying the exact displayed temporary password.
- Remaining browser validation: confirm the target user's previous session is invalidated, then authenticate with the temporary password, confirm redirect/gating to `/change-password`, set a new password, and verify normal access afterward. Use a non-critical test account, not `alex`.

## Password reset end-to-end validation — 2026-11-08

- User completed the remaining browser validation of the administrator password-reset flow; all checks passed.
- The target user's previously authenticated session became invalid after the administrator reset the password.
- Authentication with the one-time temporary password succeeded.
- The first-login gate required the user to open `/change-password` and set a new password.
- After changing the password, the user could access the application normally.
- Combined with the preceding deployment checkpoint, the complete password-reset flow is validated: reset action and confirmation, one-time password display and exact copying, session revocation, temporary-password login, mandatory password change, and normal post-change access.
- No additional code changes were required after browser validation.

## User session lifecycle security checkpoint — 2026-11-08

- User-administration audit found that deactivation and archive blocked existing sessions through account lookup, but did not revoke the persisted session records. Restoring/reactivating an account could therefore make an old session usable again.
- Deactivation and archive now revoke all sessions for the affected user in the same Unit of Work as the account-state update. Reactivation/restoration does not revive those sessions; the user must authenticate again.
- Authentication and current-user resolution now explicitly reject inactive users as well as missing or archived users, rather than relying solely on repository filtering.
- Added regression tests for session revocation on deactivation/archive and rejection of inactive accounts during authentication/current-user resolution.
- Local validation reported by the user: backend pytest **296 passed, 21 warnings**; `ruff check .` **All checks passed**.
- The scoped format check identified one touched test file. Applied Ruff's formatting-only changes to that file; no test behavior changed. Local `ruff format --check` for the six touched files must be rerun after synchronizing this final formatting commit.
- Implementation commits: `9f10cf6`, `f0c3200`, `f9a267d`, `81621b5`, `919b634`, `cceb197`; formatting commit: `66dd729`.

## Session revocation on account reactivation — 2026-11-08

- Follow-up audit identified a compatibility edge for accounts deactivated or archived before the session-revocation change: their historical session rows could still be unrevoked in the database.
- To prevent those legacy sessions from becoming valid again, activation and archive restoration now also revoke all sessions for the user. Session invalidation therefore occurs on both sides of the account availability transition: deactivate/archive and activate/restore.
- Added regression assertions for session revocation during activation and restoration.
- Commits: `af94232` (Application behavior), `b87b90d` (regression tests).
- Local backend pytest, Ruff lint, and scoped format validation are pending for these follow-up changes.

## Follow-up validation and auth-guard audit — 2026-11-08

- User local validation after the account reactivation/restoration session-revocation changes: backend pytest **296 passed, 21 warnings**; `ruff check .` passed; scoped `ruff format --check` passed for both changed files.
- The 21 warnings are existing dependency/deprecation warnings: Starlette `httpx` TestClient deprecation and `datetime.utcnow()` deprecations in price-list tests/domain code; no failures.
- Reviewed `backend/app/main.py`: `require_password_change_completed` is applied as a router-level dependency to all business and user-administration routers. The auth router remains outside that guard so login, `/auth/me`, password change, and logout remain available. This confirms first-login password enforcement is server-side, not only frontend navigation.
- Reviewed user lifecycle/domain, API router, repository, auth/current-user, session repository, and password-change service paths. Active/inactive and archived account checks are enforced in authentication/current-user resolution; all user administration mutations require the administrator application-service role check and CSRF protection at API level.
- Current audit finding closed: session revocation is performed on deactivate, activate, archive, restore, and password reset. No further change made in this pass.

## User administration frontend review — 2026-11-08

- Reviewed the current user administration API client, mutation hooks, `UsersPage`, authentication provider/route guard, and password-change page on `feat/user-first-login-password`.
- Confirmed the UI prevents role changes to archived accounts, disables actions that would remove the last active administrator, confirms archive/password-reset actions, and displays the one-time temporary password with the corrected exact-value copy implementation.
- Frontend route guard redirects users with `must_change_password` to `/change-password`; backend router-level guard independently enforces the same restriction.
- No additional frontend code changes were warranted in this audit pass.

## Customer edit validation checkpoint — 2026-11-09

- Implemented and validated the Customer edit flow on `feat/user-first-login-password`.
- Backend update handling distinguishes omitted fields from explicit `None`, so optional customer fields can be cleared without conflating them with an omitted update. Customer name and discount remain non-clearable by application rules.
- Frontend Customer edit support was added using the existing customer form/update API path; no Organization or Site behavior was changed in this stage.
- Local validation by the user:
  - backend `pytest -q`: **296 passed, 21 warnings**;
  - backend `ruff check .`: **All checks passed**;
  - scoped `ruff format --check`: **3 files already formatted**;
  - frontend `npm run typecheck`: passed;
  - frontend `npm run build`: passed; Vite transformed 1306 modules and emitted only the existing non-blocking main-chunk size warning.
- No local validation failures remain for this stage. The npm notice about a newer npm major version is informational and unrelated to the build result.


## Order instrument search by Customer Site — 2026-11-09

- Inspected the actual order creation and order-item UI, device API/domain/repository contracts, Site API, and the Customer / Organization / Site model document on the feature branch.
- Added a multi-select Site filter to the order-item `DeviceSelector`. The device list remains restricted to the order's Customer and any selected Instrument Type.
- Added an independent option to include/exclude Customer instruments whose `site_id` is null. With no selected Site, all Customer Sites remain in scope.
- Changing the selected Sites affects only the search result; it does not update `Instrument.site_id` or otherwise change permanent ownership/assignment.
- If a selected instrument becomes hidden by a changed filter, the selection is cleared to prevent adding an invisible instrument. Filter state resets when the order Customer changes.
- Site lookup failure is non-blocking: the Site filter reports its error while the device list remains usable.
- Organization selection was intentionally not added: the current Order domain/ORM/API/read contract has no Organization context field. The business model document requires cardinality and persistence to be decided before adding that selection.
- Implementation commits: `70bf39a` (Site filter), `cead4ee` (reset filter on Customer change and clarify Site-load error), and `00c4fb4` (explicit all-Sites placeholder and typed MUI Select).
- Local frontend validation is pending. Do not treat this slice as completed until the user reports `npm run typecheck` and `npm run build`.

## Order instrument search by Customer Site — local validation complete — 2026-11-09

- User ran frontend validation after the Site-filter implementation:
  - `npm run typecheck`: passed (`tsc --noEmit`);
  - `npm run build`: passed (`tsc -b && vite build`);
  - Vite transformed 1306 modules and completed the production build successfully.
- No TypeScript or build errors were reported. The Site-filter frontend slice is complete.
- No backend validation was repeated because this slice changed only the frontend.

## Next stage — Order / Organization context contract

- Begin with a read-only audit of the actual Order domain, persistence model, repository/mapper, Application use cases, API schemas/read model, and frontend create/edit flows.
- The business decision already recorded in `docs/architecture/CUSTOMER_ORGANIZATION_SITE_MODEL.md` is that Organization is selected in the context of an Order and is not a permanent Customer–Organization relation.
- Still unresolved: whether one Order may have exactly one Organization or multiple Organizations, when selection becomes required, and whether the selection is mutable after registration / document issuance.
- Do not add UI-only state or an Organization dropdown until the persistence and lifecycle contract is agreed.
- Propose the smallest set of business decisions after inspecting the current code; do not change the normative architecture or introduce a speculative model.


## Production synchronization checkpoint — 2026-11-09

- PR #18 (`feat/user-first-login-password`) was merged into `develop`; merge commit: `4e0ebc684e3a542a3a13f2d060e4c2609a8de873`.
- User synchronized the local `develop` checkout with `origin/develop`; the working tree was confirmed clean after removing eight empty untracked files.
- Database Alembic revision and the sole repository head both report `c2e5f7a9b310`; no migration upgrade was required.
- Local backend validation: `pytest -q` — **297 passed, 21 warnings**; `ruff check .` — passed.
- `ruff format --check .` reports 14 files requiring formatting (508 already formatted). This includes pre-existing/unrelated formatting debt; no mass-formatting was performed.
- Local frontend `npm run typecheck` — passed.
- Production backend restart completed; `sfera-backend.service` reported `active (running)`.
- `frontend/scripts/deploy-production.sh` completed successfully, including the production Vite build and publication to `/var/www/sfera`. Vite emitted only the non-blocking main-chunk warning (>500 kB).
- Local Nginx smoke checks returned HTTP 200 for the frontend and API health endpoint; API health response: `{"status":"ok"}`.
- DNS-based access by hostname was not required for these local server checks.
- Current synchronized branch: `develop`. Next work should begin by re-reading the current code and selecting the next independent business scenario; the previously recorded Order / Organization context contract remains unresolved and must be audited before implementation.


## Order item editing after registration — implementation checkpoint — 2026-11-09

- Business behavior: an order remains editable after registration until production work has started. Registration alone must not prevent correcting the order or filling reserved empty OrderItems.
- Domain now permits adding, updating, assigning an Instrument to, and removing OrderItems while Order status is `NEW` or `REGISTERED`.
- These mutations remain blocked for `IN_WORK`, `WAITING`, `COMPLETED`, `ISSUED`, `CLOSED`, and `CANCELLED`. The error now describes the production-work boundary rather than calling every non-NEW order active.
- Frontend exposes OrderItem editing and adding positions for both `NEW` and `REGISTERED`.
- This is an intentionally conservative first slice: the current Order lifecycle audit says the Order transitions beyond `REGISTERED` are not implemented. Per-OrderItem editability based on actual WorkflowInstance / Verification / Repair / Diagnostic activity remains a separate follow-up; do not infer that a whole-order status is a reliable per-item production state.
- Added domain and application regression tests for registered-order item changes and protection after work starts.
- Branch: `fix/order-edit-after-registration`. Local backend/frontend validation and PR creation are pending.


## OrderItem instrument assignment and missing-instrument creation — implementation checkpoint — 2026-11-09

- Started from the merged `develop` state after PR #19 (merge commit `2ff130278ce4b6e54a82e6cbdab2594283e54b5f`).
- The existing OrderItem UI already supported selecting an existing Customer instrument for a reserved empty position, but did not offer creation from that assignment flow.
- Updated the shared DeviceSelector to show each existing instrument's current Site (or "Без площадки") in search results.
- Exact serial-number matches are detected across all instruments belonging to the Customer, independently of the active Site and Instrument Type filters. The selector reports the existing card and its current Site and suppresses the create action, preventing an obvious duplicate from being created through this flow.
- When no exact serial-number match exists, the assignment flow offers creation of a minimal Instrument card. On successful creation, the new card is immediately assigned to the reserved OrderItem.
- The new card is created without a Site assignment; this does not alter any existing instrument's Site. Existing instrument Site assignments remain untouched by selection.
- Backend uniqueness constraints for serial numbers were not found in the current Instrument ORM model; this UI guard is scoped to the Customer's currently loaded instrument list and is not a database-level uniqueness guarantee.
- Frontend local validation is pending. Do not deploy until typecheck, build, and browser validation pass.


## Duplicate instrument selection in an Order — correction in progress — 2026-11-09

- User browser validation found two issues: the obsolete "Включать СИ без площадки" checkbox remained, and duplicate instrument cards already present in the Customer database could be selected and added as visually identical OrderItems.
- Removed the standalone checkbox. Instruments without a Site are now included automatically, including when a Site filter is active; the filter only narrows instruments that have a Site.
- The order selector now receives IDs of instruments already assigned to sibling OrderItems and excludes those instruments and all cards sharing their serial number.
- The selector also suppresses serial numbers that occur on multiple Customer cards. Typing such a serial reports that the database contains ambiguous duplicate cards and blocks selection/creation rather than choosing an arbitrary card.
- Added an Application-level guard for both adding an instrument to an Order and assigning one to a reserved OrderItem. It compares normalized serial numbers against instruments already on that Order, so separate database cards with the same serial cannot create duplicate-looking positions.
- Added regression tests for duplicate serials with different Instrument IDs in both add and assign flows. Backend and frontend local validation are pending; do not merge or deploy until they pass and the UI is checked again.

## Create Instrument from the main menu and global scroll-to-top — 2026-11-09

- Added a dedicated `/devices/new` route and a **«Создать СИ»** action on the global Instruments list.
- The creation page uses the existing DeviceForm and create-device mutation. It first requires selecting an active Customer because the current create API contract requires `customerId`; the Site remains optional and is loaded for the selected Customer.
- On successful creation, the user is redirected to the new Instrument card. The existing Customer-scoped creation route remains unchanged.
- Added a shared floating **«Наверх»** control in AppShell. It appears after scrolling more than 400 px and scrolls smoothly to the top; it is shared by all authenticated pages rather than copied into each page.
- Initial local validation found that `@mui/icons-material/KeyboardArrowUp` is unavailable because `@mui/icons-material` is not a frontend dependency. Replaced the icon with a text arrow inside the existing MUI Fab; no dependency was added.
- Local validation by the user completed successfully: frontend `npm run typecheck` and `npm run build` both passed; Vite transformed 1309 modules and produced the production bundle.
- Browser verification by the user passed: creation from the global Instruments list, creation without assigning a Site, redirect to the newly created Instrument card, appearance of the floating «Наверх» control on scroll, and smooth return to the page top.
- This frontend slice is locally and functionally validated. No production deployment is implied by this checkpoint.
- PR #21 was squash-merged into `develop`: `82018c893dca1499b488209e37b3bcdede2c69a5`.
- Local branch synchronization and production deployment remain separate operational steps; no production deployment is recorded here.

## OrderItem instrument assignment — local validation checkpoint — 2026-11-09

- User synchronized the feature branch through commit `2f6d866`.
- Backend local validation: `pytest -q tests/api/routers/test_order.py tests/application/order/test_order_application.py` — **20 passed**.
- `ruff check app/api/routers/order.py tests/api/routers/test_order.py` — passed.
- The initial scoped `ruff format --check` found formatting-only issues in `backend/tests/api/routers/test_order.py`. Corrected indentation and spacing in commit `7e71e9b`; no behavior changed. The user must rerun the scoped format check after pulling this commit.
- Frontend local validation: `npm run typecheck` and `npm run build` — passed. Vite emitted its non-blocking warning for a minified chunk larger than 500 kB.
- Added API regression coverage ensuring that assigning an Instrument belonging to another Customer maps `InstrumentCustomerMismatchApplicationError` to HTTP 409 rather than an unhandled server error.
- PR #20 remains open. Browser validation of the updated OrderItem assignment/search behavior and final PR checks are still required. Do not deploy as part of this stage.


## OrderItem instrument search — strict Site scope and fallback — 2026-11-09

- User confirmed the intended search rule: when one or more Sites are selected, the normal selector result must contain only instruments assigned to those selected Sites. Instruments without a Site and instruments assigned to other Sites must not be mixed into the normal result.
- If the current Site-scoped search has no matching instrument, the selector displays an informational prompt and an explicit **«Искать везде»** action. This expands the result to the Customer's instruments on other Sites and without a Site; each result continues to show its current Site.
- Creation is kept unavailable while that fallback action is still offered. After expanding the search, if no exact serial-number match exists anywhere in the Customer's cards, creation of a new Instrument card becomes available. Existing exact-match, ambiguous-serial, and already-in-order protections remain in force.
- The expanded search is temporary UI state; it does not change any Instrument's Site assignment. Changing the selected Sites returns the selector to strict Site scope; changing Customer resets the search state.
- Implementation commit: `27f8bc4`.
- Local frontend typecheck, build, and browser validation are pending. Do not merge or deploy PR #20 until the user verifies strict Site filtering, the explicit expanded-search fallback, duplicate handling, and creation behavior.


## OrderItem — создание СИ с неизвестным заводским номером — 2026-11-09

- После успешной проверки сохранения неизвестного номера пользователь предложил упорядочить блок добавления позиции и убрать растягивание на всю ширину страницы.
- Ограничена максимальная ширина блока до 760 px; группа СИ и количество остаются в компактной верхней строке с переносом; селектор занимает ширину блока; действие «Добавить позицию» перенесено на отдельную строку и визуально выделено как основное (contained), без растягивания на всю ширину.
- Коммит компоновки: `0cec3e9`. Локальные typecheck/build и браузерная проверка новой компоновки ожидаются.


- Follow-up browser validation exposed a second defect in the same flow: MUI Autocomplete cleared the typed serial on blur, which made the create action become disabled; its long empty-result message also obscured the action below the field.
- Fixed input-state handling to update only on actual typing/clear events, set `clearOnBlur={false}`, and shortened the popup empty-result text. The typed serial now remains available when focus moves to the create action.
- Follow-up implementation commit: `4dffdad`.
- Local typecheck/build and browser re-validation of unknown-serial creation are pending. Do not merge or deploy until the user confirms the field retains its value on blur and the create action opens the form with that serial prefilled.

- Browser validation exposed a UX defect: entering an unknown serial in the OrderItem Autocomplete produced “No options”, while the creation path and its disabled state were not explained clearly.
- The selector now provides explicit loading/empty-result text and explains why creating a card is unavailable (loading, empty input, existing serial, or required Site-search expansion). The action is labeled “Создать карточку СИ”.
- The selected Instrument Type is now passed into DeviceSelector so existing-serial matching can report a type mismatch accurately.
- Existing duplicate protection and the confirmed strict Site-search/fallback behavior are retained; this change does not alter backend contracts or Site assignments.
- Implementation commits: `c3f8267`, `5eb35e8` on `fix/order-item-unknown-device-creation`.
- Local typecheck, build, and browser validation are pending. Do not merge or deploy until those checks pass.


## OrderItem — расположение операций под селектором СИ — 2026-11-09

- Чекбоксы «Поверка», «Диагностика», «Ремонт», «Продажа» перенесены непосредственно под селектор «Средство измерений» и кнопку создания карточки СИ внутри селектора.
- Благодаря порядку элементов пустое состояние Autocomplete («СИ не найдено») больше не должно перекрывать кнопку создания; выбор операций и обработчики не менялись.
- Кнопка «Добавить позицию» остаётся ниже чекбоксов.
- Изменение интерфейса: локальные typecheck/build и браузерная проверка после синхронизации ветки ожидаются.


## OrderItem — create action visibility correction — 2026-11-09

- Production browser validation after PR #22 showed that the «Создать карточку СИ» action was still covered by the open MUI Autocomplete no-options popup. The earlier checkbox relocation did not resolve this overlay.
- In `DeviceSelector`, moved the create action and its disabled-reason text above the Autocomplete input. The popup opens below the input, so it cannot cover the action. The operation checkboxes remain directly below the complete DeviceSelector; the «Добавить позицию» action remains below the checkboxes.
- No search, duplicate-detection, Site-filter, creation, or order-item mutation behavior was changed.
- Branch: `fix/order-item-create-button-visibility`.
- Local typecheck/build and production browser validation are pending.


## Verification — archived state mapper correction — 2026-11-14

- Audited current Verification implementation on `develop` (`eb887867`) and local usage of `methodology`, `VerificationMethod`, and `archived`.
- Confirmed that the historical migration explicitly converted `verifications.methodology_id` into a nullable text `methodology` field and removed the FK. The current string contract is therefore an intentional migration outcome; do not restore the FK without a separate business decision.
- Confirmed a persistence defect: `VerificationMapper` did not map the inherited `archived` field in either direction, although Domain, ORM, API DTO, and frontend all expose/use it.
- Branch `fix/verification-archived-mapping`: mapper now copies `archived` in both directions; mapper tests cover ORM→Domain and Domain→ORM preservation.
- GitHub commits: `72a845b` (mapper fix), `839c538` (regression tests).
- Local backend test/ruff validation is pending. Do not merge or deploy until the user reports the scoped checks.


## Verification — action response contract — 2026-11-14

- Local validation of the archived-state mapper correction passed: 4 mapper tests, Ruff checks, and format check.
- Added explicit `response_model=VerificationRead` to the approve and reject API routes. The start route already declared this response model; the frontend consumes the same Verification DTO for all lifecycle actions.
- Commit: `d84c934` on `fix/verification-archived-mapping`.
- Local API validation is pending. Do not merge or deploy until the user reports the scoped checks.


## Verification — unsuitable reason invariant — 2026-11-14

- Local validation of the API response-model correction passed: 7 API router tests; Ruff and formatting checks passed. One existing Starlette/httpx deprecation warning remains.
- Domain validation in `Verification.mark_unsuitable` now rejects whitespace-only reasons using `reason.strip()`; accepted reason text is otherwise preserved.
- Added parameterized domain coverage for empty, space-only, and tab/newline-only reasons.
- Commits: `77e849c` (domain invariant), `5f848b0` (tests), `f106a8f` (control-character test case).
- Local domain validation is pending. Do not merge or deploy until the user reports the scoped checks.


## Verification — implementation slice locally validated — 2026-11-14

- Final branch audit against `develop` found exactly six changed files: Verification mapper, mapper tests, Verification action router, Verification Domain entity, Domain tests, and this context document. No unrelated files or database migrations are included.
- Branch `fix/verification-archived-mapping` is 9 commits ahead of `develop` and 0 commits behind it at the time of audit.
- User local validation passed after synchronizing through commit `4d1aa0a`: `tests/domains/verification/test_verification.py` — 12 passed; scoped Ruff check — passed; scoped Ruff format check — passed.
- Earlier scoped local validations also passed: Verification mapper tests — 4 passed; Verification API/router tests — 7 passed (one existing Starlette/httpx deprecation warning); Ruff and format checks passed in both stages.
- The three implementation corrections are complete: archived-state mapping in both directions, consistent `VerificationRead` response models for approve/reject, and rejection of whitespace-only unsuitable reasons.
- Before PR creation, run the combined Verification test scope (Domain, Application, API/router, and Infrastructure mapper tests) on the latest branch HEAD. Do not merge or deploy as part of this checkpoint.


## Verification — PR #26 merged and local validation — 2026-11-14

- PR #26 (`fix: correct Verification persistence and action contracts`) was squash-merged into `develop`; merge commit: `afd8f16f702d28212698139581dbd88c619dc117`.
- User synchronized the local `develop` branch with `origin/develop` using Fast-forward; the merge commit's six-file change set was received.
- Post-merge local backend validation on `develop` passed:
  `pytest -q tests/domains/verification tests/application/verification tests/api/routers/test_verification.py tests/api/routers/test_verification_actions_auth.py tests/infrastructure/mappers/test_verification_mapper.py` — **39 passed, 1 warning**.
- The only warning is the existing Starlette deprecation warning for using `httpx` with `starlette.testclient`; it does not cause test failures.
- PR-head Backend CI completed successfully before merge. No CI status was reported for the squash merge commit itself.
- No production deployment or backend restart was performed for this slice.
- Verification persistence/action-contract corrections are merged and locally validated on `develop`.


## Metrology — verification history and external source — 2026-11-14

- User confirmed that the Instrument card must show the latest known verification even when it was performed by an external laboratory and obtained from FGIS Arshin; it must not be limited to verifications performed in Sfera.
- The card's verification summary should identify the record's origin. At minimum, distinguish a verification performed/recorded in Sfera from an externally performed verification imported or recorded from an external source (for example, FGIS Arshin).
- Keep the verification date, result, and validity end date on the individual verification/history record. The Instrument card displays a derived summary from the latest applicable known record; do not duplicate editable verification dates on the Instrument entity.
- Preserve provenance on the record so users can tell who/what system supplied the information. Exact source model, import mechanism, and reconciliation rules require a separate audit of the current Arshin integration and existing Verification read contracts before implementation.
- Current Verification Domain already has `verification_date`, `valid_until`, `result`, `instrument_id`, and free-text `methodology`. Current methodology input remains free text for initial rollout; a structured Method/MethodVersion registry, managed document files, Device/Instrument applicability, and immutable revision linkage are future scope. Do not restore a methodology FK based on the historical migration without a separate design decision.
- No code or database changes are authorized by this checkpoint; this records the agreed business direction for a later implementation stage.


## Verification UI presentation checkpoint

- The verification detail page now presents the existing Verification read contract in Russian, grouped into main details, result/validity, execution history, and lifecycle actions.
- Lifecycle and result values use human-readable labels and status chips; archived records are visibly marked.
- Start/approve/reject controls use Russian labels; rejection requires a non-whitespace reason in the UI.
- No backend contract, persistence model, Arshin integration, or business lifecycle rules were changed.
- This is the first UI presentation stage only. Full browser scenario validation and final display debugging remain pending local validation.


## 2026-11-14 — Verification UI PR #27 merged

- Verification UI presentation branch `feat/verification-ui-presentation` merged into `develop` via squash.
- PR: https://github.com/iboamebi/sfera/pull/27
- Merge commit: `510aea4361fbeb7329c6312e39835f2bb99da313`.
- PR head: `3657b4b3146e92164e5feac7d3a6240adcd10dd4`; GitHub Backend CI run #1056 completed successfully.
- User local frontend validation on the feature branch: `npm run typecheck` passed; `npm run build` passed (Vite transformed 1307 modules).
- No backend, database, Arshin integration, or production deployment changes were made as part of the merge.
- Next: synchronize local `develop`, repeat frontend validation on the merged commit, then deploy frontend to production as requested and verify the Verification page in the browser.


## Verification UI — production appearance review — 2026-11-14

- Local `develop` was synchronized with `origin/develop`; working tree was clean. Merged frontend passed `npm run typecheck` and `npm run build`.
- User deployed the frontend with `frontend/scripts/deploy-production.sh`; script completed with `Production frontend deployed successfully`. Vite emitted a non-blocking chunk-size warning (main JS bundle approximately 854 KB).
- No backend restart, backend deployment, database migration, or Arshin integration was performed.
- Browser appearance review is now pending. Navigation: open `/orders`, open an order, then select the `Поверка N` link under an order item that already has a verification.
- Current Verification page still displays the raw `orderItemId` UUID as «Позиция заказа». The Order read model provides item details and verification IDs, but the Verification read DTO currently only provides `order_item_id`; review whether this should be replaced by contextual navigation or a richer read contract in a separate minimal change after visual feedback.
- Next sequence remains: visual appearance review → full lifecycle scenario → final display debugging. Use only current Sfera data/API; no Arshin assumptions.


## Verification UI — compact layout refinement

- Following production appearance review, the Verification detail page was tightened without changing API or domain contracts.
- Main details, result/validity, execution history, and lifecycle actions now use a responsive two-column layout on wider screens and a single column on narrow screens.
- Detail fields are arranged horizontally and wrap as needed; card padding and section spacing were reduced.
- Removed the raw `order_item_id` UUID from the user-facing page. The current Verification DTO does not expose an order ID or instrument details. Although the Order DTO contains item names and Verification IDs, resolving an order item from the verification page would require loading/searching the order collection; this is intentionally not added as an implicit expensive lookup. Contextual navigation requires a deliberate read-contract decision.
- No backend, database, lifecycle, or Arshin changes.
- Next: local frontend typecheck/build, then production visual recheck; only after appearance is accepted proceed to full lifecycle scenario testing.


## Verification UI — compact layout merged (PR #28)

- PR #28 `ui: compact Verification detail layout` merged into `develop` by squash.
- Merge commit: `c1cb0dab9190c04751b2488e85c3ed8099666a00`.
- Frontend page now uses responsive two-column layout on wide screens and one column on narrow screens; card padding/spacing reduced; detail fields wrap.
- Raw `order_item_id` UUID removed from the user-facing Verification page. Current Verification read DTO does not expose Order/Instrument context; contextual navigation remains a separate read-contract decision.
- User local validation on PR head `1b14d2c`: `npm run typecheck` passed; `npm run build` passed (Vite emitted existing >500 kB chunk advisory).
- Backend CI #1062 succeeded on PR head `1b14d2c`; no review comments or threads.
- No backend, database, lifecycle, or Arshin changes. Production has not yet received this compact-layout refinement.
- Next: synchronize local `develop`, validate merged frontend, deploy frontend only, then inspect appearance in production before starting full Verification lifecycle scenario.


## Verification UI — instrument context

- Production scenario feedback: Verification creation and transition to `IN_PROGRESS` work, but the detail page lacked the measuring instrument identity and attributes.
- The backend `VerificationRead` schema already includes nullable `instrument_id`; the frontend DTO/model/mapper had omitted it. No backend contract or database change is required.
- The Verification page now uses the existing Device detail query for the linked instrument and the existing InstrumentType detail query for its type name. It displays instrument name, type, serial number, registry number, modification, manufacture year, and inventory number, with separate loading/error handling for the related reads.
- The raw order-item UUID remains hidden. No order lookup, Arshin integration, lifecycle change, or persistence change was introduced.
- Branch: `feat/verification-instrument-context`. Local typecheck/build and browser validation are pending.


- User local validation completed on branch head `a7cb2adb`: `npm run typecheck` passed and `npm run build` passed (1307 modules; existing >500 kB bundle advisory not emitted in this build).
- GitHub Backend CI run #1065 completed successfully. PR review submissions and inline review threads are empty.
- PR #29 is ready for merge; production browser validation remains pending and must happen after merge/deployment.


## Verification — validity duration and correction
- Approval now accepts either a manually entered `valid_until` date or a duration in calendar years plus the operator's IANA timezone. When duration is used, the application captures one UTC `decision_at`, converts it to the supplied timezone, adds the requested number of calendar years, then subtracts one day.
- A February 29 anniversary that falls in a non-leap year is clamped to February 28 before subtracting one day.
- The frontend displays a preview based on the operator's current local date, but the backend remains authoritative and calculates from the actual persisted decision timestamp. An optional manually entered final date overrides the calculation.
- A separate correction operation is available only for a non-archived Verification with a DECIDED/SUITABLE result and an existing validity date. It requires a non-blank reason and writes an append-only `verification.valid_until_corrected` audit record with old/new dates and the reason.
- Approval and correction remain restricted to METROLOGIST and ADMIN and require authenticated, CSRF-protected API routes.
- Branch: `feat/verification-validity-correction`. Backend domain/application/API tests and frontend typecheck/build are pending local validation. Do not merge or deploy before those checks and user confirmation.


## Verification Decision Correction Checkpoint — 2026-11-14

A new backend use case is being implemented on branch `feat/verification-decision-correction`.

Business rule confirmed:
- A decided Verification may have its result corrected in either direction: SUITABLE ↔ UNSUITABLE.
- Every correction requires a non-blank correction reason.
- A corrected SUITABLE decision requires `valid_until` and clears `unsuitable_reason`.
- A corrected UNSUITABLE decision requires a non-blank `unsuitable_reason`, clears `valid_until`, and retains the correction reason separately.
- `decision_at` is updated to the correction timestamp.
- Each correction appends an immutable AuditRecord with old/new result, validity date, unsuitable reason and decision timestamp; the correction reason is stored as AuditRecord.reason.
- Only METROLOGIST / ADMIN may execute the use case, enforced in Application.

Current implementation files:
- Domain: `backend/app/domains/verification/entities/verification.py`, `backend/app/domains/verification/exceptions/__init__.py`.
- Application: `backend/app/application/verification/commands/correct_verification_decision.py`, `backend/app/application/verification/services/verification_application_service.py`.
- API: `backend/app/api/routers/verification_actions.py`, `backend/app/schemas/verification.py`.
- Tests: domain, application audit/authorization and API auth/CSRF tests.
- Authorization contract updated in `docs/architecture/AUTHORIZATION.md`.

No database migration is expected: Verification persistence already stores result, valid_until, unsuitable_reason and decision_at; audit uses the existing append-only audit tables.

The separate PR #31 (instrument-name link to Device card) remains open and has not been merged; do not merge without explicit user authorization. Its browser validation was confirmed by the user, although the PR body still needs its validation note refreshed.

Next: complete backend tests/CI, then implement the correction form in the Verification page after the branch coordination with PR #31 is resolved. Order operation-state read model and presentation remain a separate subsequent stage.


## Order — multiple verifications and per-position status — 2026-11-14

- Current backend already permits multiple Verification records for one OrderItem; the previous single-verification limitation was only in the OrderItems frontend condition that hid «Создать поверку» after the first record.
- Order read contract previously exposed only `verification_ids`. It now includes a per-item `verifications` summary: ID, creation timestamp, verification date/type, lifecycle status, result, validity end date, and archived flag. Existing IDs are retained for compatibility.
- Verification summaries are sorted by `created_at` and ID. The UI assigns one sequential number across all positions in an order, avoiding repeated «Поверка 1» labels for different positions.
- Each record is displayed with its lifecycle/result state and validity date where available. Creating another Verification remains possible whenever the position requests verification and has an assigned Instrument.
- Order already has `planned_issue_at`; the existing «Планируемая выдача» field remains the source of the estimated pickup date. This slice does not infer an ETA from verification durations or add scheduling logic.
- Do not label an entire instrument/order as ready solely from one Verification if other requested operations (repair/diagnostics) are not represented in this read model. A latest unsuitable or unfinished Verification must not be masked by an older suitable record.
- Branch: `feat/order-verification-status-summary`. Backend/frontend local validation is pending. No merge, production deployment, backend restart, or database migration has been performed.

## Verification decision correction backend consolidated on develop — 2026-11-14

- Enforced the one-way correction rule in the Verification Domain: `UNSUITABLE → SUITABLE` is rejected; a positive result requires a new Verification.
- Added Domain and Application regression tests proving the prohibited correction does not mutate the Verification or append audit records.
- Corrected the verification-start audit test expectation: one AuditOperation groups two AuditRecords (verification.started and order.started_work).
- No database migration. Frontend correction UI is the next integration stage; no production deployment or backend restart.


## Verification decision correction UI consolidated on develop — 2026-11-14

- Added the typed frontend API client and React Query mutation for audited decision correction.
- Exposed the correction form only for non-archived, decided verifications; the UI permits `SUITABLE → UNSUITABLE` and directs users to create a new Verification for a positive result after an unsuitable decision.
- The correction form requires an unsuitable reason and a separate correction reason, and refreshes the Verification detail after success.
- Preserved the current `develop` Verification page and validity-correction behavior; validity form now resets its date when server data changes and disables unchanged submissions.
- Backend one-way enforcement and regression tests are already on `develop` (`43dae81`). No migration, deployment, or backend restart.

## Order — multiple verifications and per-position status locally validated — 2026-11-14

- Local `develop` is synchronized with `origin/develop` at `1aa21e0`; working tree is clean.
- Backend mapper regression test passed: `1 passed`. Scoped Ruff check passed; all five scoped files are formatted.
- Frontend `npm run typecheck` passed. `npm run build` passed (1313 modules); Vite reports the existing advisory that a minified chunk exceeds 500 kB.
- Rechecked the implementation files from PR #36 against `develop`: all five backend and all four frontend implementation files are identical. Only `docs/AI_CONTEXT.md` differs; the feature branch checkpoint is older. No code needs to be transferred from PR #36, and the PR is left open pending a separate cleanup decision.
- No production deployment, backend restart, database migration, or PR merge was performed.
- Next: browser scenario review of an order with multiple positions and multiple verifications per position. Confirm global numbering, per-verification lifecycle/result/validity display, ability to create another verification, and that an older suitable result does not mask a newer unsuitable or unfinished result. Verify the order's planned issue date remains the displayed estimate; do not infer readiness from verification alone when other requested operations are outside the read model.


## Order — preserve verification history when starting work — 2026-11-14

- Browser scenario exposed data loss: starting a Verification also transitions its Order to `IN_WORK`. The Order repository saves the aggregate through `OrderMapper.to_model()`.
- The previous mapper cleared and recreated every ORM OrderItem. Since `OrderItem.verifications` uses `cascade="all, delete-orphan"`, this deleted all Verification rows attached to the order's positions when any Verification was started.
- Updated the mapper to reconcile OrderItems by ID: update existing ORM rows in place, add genuinely new rows, and remove only positions absent from the domain aggregate. Existing child relationships are preserved for retained positions.
- Added an Infrastructure mapper regression test asserting that starting the order and mapping it back preserves the same OrderItem and its Verification relationship.
- Local regression test passed (2 tests). The first import cleanup in `5223bc0` did not satisfy Ruff: the configured isort behavior requires aliased and non-aliased imports from the same module to be separate blocks. Split the Verification imports accordingly in `164f4c1`. Local Ruff re-validation is pending. No database migration, deployment, backend restart, or PR merge.

## Verification start — multi-position application regression — 2026-11-14

- Local Ruff validation passed after the import sorting correction; `develop` was synchronized with `origin/develop` and the working tree was clean at `fa93f9e`.
- Reviewed the actual VerificationApplicationService.start implementation and existing application tests. The existing start test covered only a single OrderItem.
- Added an application regression test with two OrderItems and one Verification per item. Starting the first Verification must preserve both OrderItems and leave the second Verification in CREATED state.
- The infrastructure mapper regression independently covers preservation of ORM OrderItem/Verification relationships during aggregate persistence.
- New application regression test requires local pytest and Ruff validation. No production deployment, backend restart, database migration, or PR merge.

- Local validation after `ab8fc64`: application verification tests passed (22), mapper tests passed (2), Ruff lint passed. Ruff format check identified two missing blank lines between test functions in the application test file.
- Corrected only those formatting boundaries in `3d788ba`; formatter re-validation is pending.

- Follow-up to the formatter check: the application test file had an extra blank line at EOF. Removed it in `2fd591d`; local `ruff format --check` confirmation is pending.


## Verification start — SQLAlchemy persistence path review — 2026-11-14

- Reviewed the current `develop` implementations of `OrderRepositorySQLAlchemy`, `OrderMapper`, `Order` / `OrderItem` / `Verification` ORM models, `VerificationRepositorySQLAlchemy`, `VerificationMapper`, `VerificationApplicationService.start`, and `SqlAlchemyUnitOfWork`.
- The start use case loads the full Order aggregate through `get_by_order_item_id`, changes the Order status, then saves the aggregate before saving the Verification status.
- `OrderMapper.to_domain` reads every OrderItem. `OrderMapper.to_model` reconciles retained ORM OrderItem objects by ID and mutates them in place. This preserves their existing child relationships and avoids triggering the `delete-orphan` cascade on retained positions.
- `OrderItem.verifications` is explicitly configured with `cascade="all, delete-orphan"`; preserving ORM OrderItem identity is therefore required.
- Existing coverage is split: application regression uses in-memory fake repositories; mapper regression checks ORM relationship identity in memory. Neither currently demonstrates a SQLAlchemy flush/commit followed by a fresh-session reload against a database.
- No persistence code change is justified by the current code review. Next validation stage: inspect the repository's actual DB test setup and add a focused SQLAlchemy persistence regression only if it can be done with the existing test infrastructure. Do not claim DB-level persistence is proven until that test passes.
- No migration, production deployment, backend restart, or PR merge.


## Verification start — DB test infrastructure assessment — 2026-11-14

- Reviewed local test-infrastructure inventory reported by the user and the corresponding current GitHub files.
- `backend/tests/conftest.py` only imports `app.db.model_registry`; it defines no engine, session, transaction, or database fixtures.
- Existing repository tests use fake sessions. The only `create_engine` / `sessionmaker` setup found in the reported search is the application database configuration in `app/db/database.py`, which binds directly to `settings.DATABASE_URL`.
- ORM models use PostgreSQL-specific `sqlalchemy.dialects.postgresql.UUID` through `BaseModel`. No SQLite test compatibility or isolated test database configuration is currently established by the inspected code.
- Therefore, adding a DB integration test that silently connects to the application's configured database would be unsafe; adding an ad hoc SQLite harness would require compatibility work not justified by the current regression.
- No DB-level test or persistence code change has been made. The application and mapper regressions remain valid at their respective layers, but a real flush/commit/reload regression is still unproven.
- Next decision: establish an explicit isolated PostgreSQL test database/fixture (with schema lifecycle and cleanup) before adding the persistence integration test. Do not point tests at the production database. No migration, deployment, backend restart, or PR merge.


## Isolated PostgreSQL integration-test database — 2026-11-14

- Added `backend/compose.integration.yaml` with a dedicated disposable PostgreSQL 17 container, database/user `sfera_test`, test-only credentials, and host binding restricted to `127.0.0.1:55432`.
- The Compose service has no host bind mount or named volume and uses a separate Compose project name. It does not connect to or reuse the application's configured PostgreSQL service.
- Added `backend/tests/integration/README.md` with explicit start, `DATABASE_URL`, Alembic migration, and teardown commands.
- The test schema is created through the real Alembic migration chain, not `Base.metadata.create_all()`, so migration-managed PostgreSQL behavior is retained.
- No application runtime code, existing tests, database migrations, or production configuration changed.
- Commits: `65948ad` (isolated PostgreSQL service), `a869b69` (test database instructions).
- Next local validation: start the disposable container, apply `alembic upgrade head` using only the documented test URL, confirm the Alembic head, then tear down the container. Do not run the application backend against this database.
- After successful local validation, add an integration-only SQLAlchemy session fixture and a flush/commit/fresh-session regression for starting one Verification in a multi-position Order.


## Isolated PostgreSQL setup — Alembic revision graph correction — 2026-11-14

- The first disposable PostgreSQL migration attempt failed in Alembic revision graph processing with `KeyError: 'c5ce4959d90d'`; the Compose cleanup trap removed the test container/network afterward.
- The revision identifiers are unique. The graph defect was in `c7e4a91d2b60`: it declared `c5ce4959d90d` as a merge parent even though that revision is already an ancestor of `b6c1e8f3a420` through `c5ce4959d90d → 22ae78ebd152 → 5def9c7caf65 → be6d8dc2f696 → 8f4c2d1a9b30 → d1f7a8c9e2b4 → 071a88b4b6da → b6c1e8f3a420`.
- Removed only the redundant `c5ce4959d90d` parent from the merge revision. The corrected merge parents are `9b1c7d4e2f30` and `b6c1e8f3a420`; the branch remains included through the latter.
- Commit: `90e4898` — `fix: remove redundant Alembic merge parent`.
- Next local validation: pull `develop`; run `alembic heads --verbose` and `alembic history --verbose`; then retry `alembic upgrade head` only with the explicit disposable PostgreSQL URL from `tests/integration/README.md`. Confirm `alembic current`, then let the cleanup trap remove the test container. Never use the application's default database URL.


## Isolated PostgreSQL — bootstrap for the one-time data-reset migration — 2026-11-14

- The disposable PostgreSQL migration run successfully passed the Alembic graph and applied migrations through `9f2a6c4d8e14`, then stopped at `a6c8e1f3b520`.
- The reset migration intentionally requires exactly one `users` row with `username='alex'` and `role='admin'`. A brand-new integration database has no user rows, so the guard correctly refused to run. The Compose cleanup trap removed the disposable database; no application database was used.
- Reviewed the actual migration, `User` ORM model, initial users table schema, role migration, and integration README. No production migration or runtime behavior should be weakened for this test-only bootstrap.
- Updated `backend/tests/integration/README.md` to migrate the disposable database to `9f2a6c4d8e14`, insert a placeholder `alex/admin` row with a fixed test-only UUID and unusable password marker, then run `alembic upgrade head`. The reset migration then executes unchanged and retains that placeholder. The container teardown removes it.
- Commit: `61286fc` — `docs: bootstrap disposable admin for integration migrations`.
- Next local validation: repeat the disposable PostgreSQL migration procedure exactly as documented, confirm `alembic current` is `c2e5f7a9b310`, and allow cleanup to remove the container. Do not use any non-test database URL or run the application backend against this database.

- README follow-up: the bootstrap now runs `psql` inside the disposable Compose container (no host `psql` dependency) and explicitly supplies the required `archived=FALSE` column from the initial users schema. Commit: `b6d0c02`.


## Integration migration retry — virtual environment — 2026-11-14

- The latest local retry stopped before any Alembic migration ran: shell reported `alembic: command not found`. The project virtual environment was not activated in that shell.
- Compose cleanup succeeded and removed the disposable PostgreSQL container/network. No application database was involved.
- Updated `backend/tests/integration/README.md` to activate `.venv` before running integration migration commands.
- Commit: `5408277` — `docs: activate backend venv for integration migrations`.
- Next: pull `develop`, activate `.venv`, then repeat the disposable PostgreSQL migration/bootstrap procedure. Expected revision remains `c2e5f7a9b310`.


## Verification persistence — disposable PostgreSQL migration and regression test — 2026-11-14

- User successfully ran the complete Alembic chain against the isolated Compose PostgreSQL database. The one-time reset migration ran after the disposable `alex/admin` placeholder bootstrap; final revision is `c2e5f7a9b310 (head)`.
- The integration database is separate from application/prod PostgreSQL and is removed by the documented Compose cleanup trap. No production database or backend process was used.
- Reviewed current `develop` implementations of `VerificationApplicationService.start()`, `OrderRepositorySQLAlchemy`, `VerificationRepositorySQLAlchemy`, audit repositories, `OrderMapper`, ORM relationships, and SQLAlchemy Unit of Work.
- Added `backend/tests/integration/test_verification_persistence.py`. It uses actual PostgreSQL, actual SQLAlchemy repositories and application service, a committed seed transaction, the service's commit boundary, and a fresh session for assertions. It checks both OrderItems survive, the started Verification is `IN_PROGRESS`, the other remains `CREATED`, and the Order becomes `IN_WORK`.
- The test is explicitly opt-in via `SFERA_INTEGRATION_DATABASE_URL`, refuses any URL other than `postgresql+psycopg2://...@127.0.0.1:55432/sfera_test`, and verifies Alembic head `c2e5f7a9b310` before writing. With no explicit URL it skips. It does not use the application's global database engine.
- `backend/tests/integration/README.md` documents how to run the test after migrations.
- GitHub commits: `57299d0` (integration regression), `1ed4b8b` (tighten DB guard / mock dispatcher), `60c7621` (run instructions).
- Next local validation: pull `develop`, activate backend `.venv`, start the disposable PostgreSQL service, apply the documented migrations/bootstrap, set `SFERA_INTEGRATION_DATABASE_URL="$DATABASE_URL"`, then run `pytest -q tests/integration/test_verification_persistence.py`. Run Ruff check/format on the new test. Keep the cleanup trap active. Report results before proceeding to any further changes.
- No production migration, deployment, backend restart, or PR merge.

## Integration PostgreSQL bootstrap — primary-key collision — 2026-11-14

- The latest local run stopped during the disposable `alex/admin` bootstrap, before the persistence test or Ruff commands. PostgreSQL rejected the fixed placeholder UUID because that primary key already existed in `users`; the cleanup trap removed the disposable container/network.
- Reviewed the actual `a6c8e1f3b520` migration: its precondition is exactly one row with `username='alex' AND role='admin'`; it does not require a particular UUID or password and preserves that row.
- Updated the integration README bootstrap to be collision-safe and repeatable: preserve an existing `alex/admin`; fail explicitly if `alex` exists with another role; otherwise insert the placeholder using PostgreSQL `gen_random_uuid()` instead of a hard-coded primary key.
- Commit: `17717b4` — `docs: make disposable admin bootstrap collision-safe`.
- No application migration or production code changed. The failed run did not reach the persistence test or style validation; the disposable DB was cleaned up.
- Next: pull `develop` and repeat the documented disposable PostgreSQL flow. Report the migration/current revision, integration pytest, Ruff check and Ruff format results. Do not reuse an application database URL.


## Verification persistence integration — successful local run — 2026-11-14

- User completed the disposable PostgreSQL migration chain to `c2e5f7a9b310 (head)`.
- `pytest -q tests/integration/test_verification_persistence.py`: **1 passed**. This confirms the real SQLAlchemy commit/fresh-session regression: both OrderItems remain, the started Verification is `IN_PROGRESS`, the second remains `CREATED`, and the Order is `IN_WORK`.
- `ruff check tests/integration/test_verification_persistence.py`: passed.
- `ruff format --check` reported only three formatting changes. Applied those exact formatting-only changes on `develop` in commit `d62c7be`; the integration test itself does not need to be rerun for the already-passed persistence assertion, but local Ruff format check should be repeated after pulling.
- The disposable PostgreSQL container/network were removed by the cleanup trap. The reported SSH message `Connection to top.vlsfera.ru closed.` appeared after test completion and cleanup; it does not indicate that pytest or migrations were interrupted. No production database, deployment, or backend restart was involved.


## Active verification per order item — implementation checkpoint

Дата: 2026-11-14

Зафиксировано бизнес-правило:

- Для одной позиции заказа допускается не более одной неархивной активной поверки.
- Активные статусы: `CREATED` и `IN_PROGRESS`.
- `DECIDED` не блокирует следующую поверку.
- Архивная запись не блокирует создание новой поверки.
- После завершения текущей поверки новая запись в той же позиции разрешена.

Реализация в GitHub `develop`:

- Application Service проверяет наличие активной поверки через VerificationRepository.
- Infrastructure Repository выполняет запрос по `order_item_id`, `archived=false` и статусам CREATED/IN_PROGRESS.
- API возвращает HTTP 409 при попытке повторного создания.
- OrderItems вместо действия создания показывает `Есть активная поверка`.
- PostgreSQL partial unique index `uq_verifications_one_active_per_order_item` обеспечивает ограничение на уровне БД.
- Alembic migration: `7a9d2e4c6b10`; перед созданием индекса migration явно проверяет отсутствие дублирующихся активных записей и завершится ошибкой с понятным сообщением, если они есть.
- Добавлены Application, API, Infrastructure repository tests.

Локальная проверка после синхронизации обязательна: focused backend tests, Ruff check/format, Alembic upgrade на disposable integration DB, integration persistence test, frontend typecheck/build и browser scenario review.

Не выполнять production deployment автоматически.


## Active verification UI review checkpoint — 2026-11-14

- Reviewed the current order-item verification flow on `develop`: active state is derived from non-archived `CREATED` / `IN_PROGRESS` records; completed `DECIDED` records remain in the visible history and do not block creation.
- The create mutation invalidates the order detail query after success, and the UI navigates to the newly created verification.
- Corrected the active-verification chip to use the neutral default MUI color rather than warning color, matching the agreed UI behavior.
- Commit: `4166cec6b91fa7217c3aae2198e91d09bba5db67`.
- Local frontend typecheck/build and browser scenario review are pending.


## Order item — latest completed verification summary — 2026-11-14

- Updated the order-item verification summary: all active/non-decided records remain visible; among `DECIDED` records, only the latest by `createdAt` (ID as deterministic tie-breaker) is shown.
- Visible records are ordered chronologically by creation time. The underlying order payload and verification records are not modified; the full verification history remains intact.
- The active-verification guard and create/start/decision lifecycle are unchanged.
- Commit: `c91eca0517c2d70e889734c2204d1da0b34e3afa`.
- Local frontend typecheck/build and browser scenario validation are pending.


## Order — assign instruments to pre-created positions during work — 2026-11-14

- Clarified the workflow: receiving may create group positions (for example, 20 manometers) before concrete Device records exist. Once work starts on other positions, operators must still be able to create/register those Devices and assign them to the already-existing unassigned positions.
- This does not permit adding/removing OrderItems or changing requested operations after work starts. It only permits assigning an instrument to an existing item whose `instrument_id` is null while the Order is `IN_WORK`.
- Domain assignment continues to reject other terminal/waiting statuses, duplicate instruments in the same order, and reassignment of an already-filled item. Application-level customer ownership, serial-number duplication, and conflicting active-order checks remain unchanged.
- Frontend exposes only the existing “Назначить СИ” action for unassigned items in an `IN_WORK` order; the general editable controls and “Добавление позиций” card remain unavailable.
- Added domain regression coverage for allowed assignment during work and rejection of replacing an already assigned instrument.
- Local backend/frontend validation and browser review are pending. No migration, production deployment, backend restart, or PR merge.


- Local validation for the in-work instrument assignment change: 27 focused domain tests passed; frontend typecheck and production build passed (1313 modules). Ruff identified one overlong status-guard line and the corresponding formatter adjustment; corrected that exact line in commit `fc011af`. Re-run Ruff check/format locally after pulling. The Vite chunk-size notice is advisory and did not fail the build. Browser scenario review remains pending.

## Order — create and assign a missing instrument during work — 2026-11-14

- Browser review confirmed that assigning an existing instrument to an unassigned order item in IN_WORK works, but creating a missing instrument from the same flow was unavailable.
- Reviewed DeviceSelector: the parent passed onCreateDevice, and the selector already calculated duplicate/loading guards and a disabled reason, but rendered no control that invoked the callback. The create form in OrderItems was therefore unreachable.
- Added a “Создать новое СИ” action to DeviceSelector. It passes the entered serial number into the existing CreateDeviceForm flow, keeps creation disabled while the device list is loading, when the serial is blank, when an exact serial match already exists, or while a selected-site search has not been expanded to all sites.
- The existing create mutation still creates the Device for the order's Customer and then assigns it to the existing unassigned OrderItem. No order-item add/remove permissions or status rules changed.
- Frontend typecheck/build and browser validation are pending. No backend change, migration, production deployment, backend restart, or PR merge.


## Instrument serial uniqueness — Customer + Instrument Type — 2026-11-14

- Confirmed business rule: a serial number is unique within the pair `customer_id + instrument_type_id`. The same serial may legitimately occur on different instrument types for one Customer; duplicates for the same Customer and type are forbidden.
- The previous order-item DeviceSelector compared serials only within Customer, so an existing instrument of another type incorrectly blocked creation. Matching, ambiguity detection, and duplicate filtering now include Instrument Type.
- Backend DeviceRepository exposes a scoped serial lookup. DeviceApplicationService checks uniqueness on both create and serial-number update; API maps conflicts to HTTP 409.
- Added PostgreSQL unique expression index `uq_instruments_customer_type_serial` over Customer, Instrument Type, and normalized `lower(btrim(serial_number))`. The migration checks for existing same-scope duplicates first and fails with a clear error rather than modifying business data.
- Application tests cover duplicate rejection within one type and allowed reuse across different types; infrastructure lookup coverage added.
- Migration: `d4e8a1c6f230`, based on `7a9d2e4c6b10`.
- Local backend tests, Ruff, Alembic migration on the disposable PostgreSQL database, frontend typecheck/build, and browser validation are pending. No production migration, deployment, backend restart, or PR merge.


## Instrument creation — reuse known Instrument Type — 2026-11-14

- Confirmed UX rule: request only information that is not already known. When creating a Device from an existing OrderItem, reuse its `instrument_type_id`; do not ask the operator to select the type again.
- `CreateDeviceForm` now hides the Instrument Type selector when `instrumentTypeId` is supplied and does not fetch the shared Instrument Type list in that case. Standalone creation still loads and asks for the type.
- `useInstrumentTypes(enabled)` now supports disabling the query when the type is already known.
- Commits: `8f0d13a` (skip known type lookup), `a6af419` (reuse order-item type).
- User confirmed that Instrument names and Instrument Types are shared catalogues across Customers. The current free-text `Instrument.name` is a temporary UI placeholder, not an approved catalogue model. A separate shared nomenclature catalogue with search, duplicate/similarity analysis, aliases, and controlled population requires domain/API/schema analysis before implementation.
- Local frontend typecheck/build after these two commits is pending. No migration, production deployment, backend restart, or PR merge.


## Instrument creation — known type validation and production frontend deployment — 2026-11-14

- User confirmed frontend `npm run typecheck` and `npm run build` passed after commits `8f0d13a` and `a6af419`.
- User also confirmed successful production frontend deployment: `dist/` copied to `/var/www/sfera`, ownership and permissions corrected, deployment script reported success.
- This confirms only the frontend deployment. No backend code, backend process, or production database was changed for this step.

## Shared instrument nomenclature catalogue — current code analysis — 2026-11-14

- User decision: the Instrument nomenclature catalogue is global/shared across all Customers, like Instrument Types.
- Current `Instrument.name` is a nullable free-text field on the individual `instruments` row. User explicitly identified it as a temporary placeholder and not the future catalogue model.
- Existing `InstrumentType` is a separate global domain with its own Domain entity, repository interface, Application Service, SQLAlchemy repository/mapper, API router, dependency providers, schemas, frontend feature, and route. It contains classification/type metadata (`name`, manufacturer, model, measurement type, accuracy class, verification interval, description); it must not be repurposed as the nomenclature catalogue.
- Device creation currently accepts free-text `name` in `DeviceCreate` and `CreateDeviceForm`. Device mapper/domain currently carry that string directly. A catalogue integration therefore needs an explicit relationship/identifier and a compatibility plan for existing API/read contracts; simply replacing the input with a dropdown is insufficient.
- Proposed design for review, not yet an approved implementation contract: a separate global `InstrumentNomenclature` entity, associated with an Instrument Type, with one canonical display name and separately managed aliases. Search should normalize case/spacing/punctuation, resolve exact canonical/alias matches, and return near-match suggestions for operator review; fuzzy matches must not silently auto-select or rewrite a record. Catalogue population should be an explicit controlled create action after duplicate/similarity checks.
- Before implementation, settle whether each nomenclature belongs to exactly one Instrument Type or may be shared by multiple types. This affects the relational model and type-scoped search/duplicate rules.
- No catalogue code, migration, or production change has been made yet.


## Verification cancellation workflow — implementation in progress — 2026-11-14

- User approved direct implementation in `develop`, without a separate PR.
- Business rules: CREATED may be cancelled without a reason; IN_PROGRESS may be cancelled only with a non-blank reason; DECIDED cannot be cancelled. Existing DECIDED invalidation/correction actions are unchanged.
- Cancellation is a distinct terminal status, retained in verification history and append-only audit. Cancellation reason is stored separately from unsuitable reason.
- The Order status is not reverted when a verification is cancelled; an Order can contain other work in progress.
- Verification detail page includes a back-to-`/orders` action and returns to orders after successful cancellation.
- Backend status enum and nullable cancellation_reason require the Alembic migration `f7c2a9e4b610`; migration has not been applied to any database.
- Implementation commit: `1e88b865424913c3feb08c46c40b6a627e1d7e60`. Follow-up code/test/documentation validation is pending; do not deploy until local validation passes.

## Verification cancellation — PostgreSQL persistence validation — 2026-11-14

- User confirmed frontend typecheck and production build passed: `tsc --noEmit`, `vite build`, 1315 modules.
- Backend Ruff check and focused tests passed earlier: Ruff clean, 35 files formatted, 60 focused tests passed.
- Disposable PostgreSQL migration chain applied successfully through `f7c2a9e4b610 (head)`. Existing persistence integration test passed.
- Added a second opt-in PostgreSQL integration test that exercises the real `VerificationApplicationService.cancel()` and SQLAlchemy repositories: cancellation from IN_PROGRESS requires and persists a reason; cancellation from CREATED accepts no reason; both status changes and audit records persist; the active slot is released; Order remains IN_WORK.
- User ran both PostgreSQL integration tests: **2 passed**. Ruff check passed. Ruff format check identified one formatting-only adjustment; corrected on `develop` in the follow-up style commit.
- Next local validation: pull `develop`, rerun Ruff check/format for `tests/integration/test_verification_persistence.py`, then proceed to browser review of CREATED/IN_PROGRESS cancellation, DECIDED unchanged, and post-cancellation ability to create a new verification.
- No production migration, deployment, backend restart, or PR merge.


## Verification cancellation — production schema and order-position display — 2026-11-14

- User explicitly approved applying migrations to the application database `sphere`.
- Applied Alembic through `f7c2a9e4b610 (head)`; verified database `sphere` contains `verifications.cancellation_reason`. No backend restart was performed.
- User request: cancelled verifications must no longer appear under an OrderItem. This is display-only: records remain in the database and verification/audit history is not deleted.
- Frontend order item display now filters out status `CANCELLED`; cancelled records are also excluded from visible verification numbering, avoiding gaps. DTO/domain frontend status unions include `CANCELLED`.
- Implementation commits: `2ef6f5e`, `ad15671`, `871b739`. Local frontend validation and browser review are pending.

## Verification return navigation — 2026-11-14

- User requested that verification detail return to the Order from which the verification was created, instead of always returning to the Orders list.
- When a verification is created from an OrderItem, frontend now passes the source Order route as `returnTo` in the verification URL.
- Verification detail uses that route for both the back button and successful cancellation; direct/legacy verification URLs fall back to `/orders`.
- The return path is restricted to `/orders/*` before navigation.
- Commits: `97e84ff`, `59d9090`, `3e57f1f`.
- Local frontend validation and browser review are pending.

## General Verification Page — analysis checkpoint — 2026-11-15

Current develop state reviewed from GitHub after the completed verification cancellation/return-navigation work.

### Confirmed current implementation

- Verification API currently exposes only GET /verifications/{verification_id} and POST /verifications; there is no general Verification list endpoint.
- Verification persistence is already isolated behind VerificationRepository, but its current contract contains only get, has_active_for_order_item, and save.
- The existing VerificationRead contract contains the verification facts needed by the detail page, but does not contain Order/Customer display context.
- Order read-side code already demonstrates the project's established read-model pattern: dedicated read model → read repository → application read service → API schema.
- Existing frontend Verification slice contains detail read/mutations but no list query/page.
- The current router has /verifications/:verificationId only; /verifications is not defined.
- The existing OrderItem verification summary is intentionally a compact nested read contract and is not sufficient as the data source for a general Verification page.

### Minimal proposed stage

Introduce a dedicated Verification read slice for the general page:

1. Domain read model + read repository interface for Verification list data.
2. Infrastructure read repository using the existing Verification/OrderItem/Order/Customer/Instrument/InstrumentType relationships.
3. Application VerificationReadService.
4. GET /verifications/ read endpoint with a dedicated list response contract.
5. Frontend list API/model/query and /verifications page.
6. Search/filter by the fields actually exposed by the read contract; status/result filters must use current lifecycle/result values.
7. Navigation from a row to the existing Verification detail page.

The list is a read-only projection. It must not introduce business mutations, duplicate verification facts, or change lifecycle rules.

### Confirmed gaps / unresolved questions

- Server-side pagination is not currently required by an established business contract; do not add speculative pagination in this first slice.
- Search/filter semantics should remain presentation/read concerns until a concrete need for server-side querying appears.
- External/FGIS Arshin provenance is an approved future direction but is not implemented in the current Verification persistence/read contract; the general page must not invent an external-source field.
- No authorization expansion is required: Verification read routes are already authenticated, and no new state-changing permission is introduced.
- The current Verification detail page still receives source-order navigation through returnTo; the general list should navigate directly to /verifications/{id} without manufacturing a source Order context.

### Files expected to be touched in this stage

Backend:
- backend/app/domains/verification/read_models/...
- backend/app/domains/verification/repositories/...
- backend/app/application/verification/queries/...
- backend/app/infrastructure/verification/...
- backend/app/schemas/verification.py
- backend/app/api/routers/verification.py
- corresponding focused tests.

Frontend:
- frontend/src/features/verifications/api/...
- frontend/src/features/verifications/model/...
- frontend/src/pages/verifications/VerificationsPage.tsx
- frontend/src/app/router.tsx
- corresponding frontend type/build validation.

No implementation change has been made yet in this checkpoint.

## General Verification Page — implementation checkpoint — 2026-11-15

Implemented the first independent slice of the general Verification page.

### Backend

- Added a dedicated Verification read model and read repository contract.
- Added SQLAlchemy read repository loading Verification together with OrderItem, Order, Customer, Instrument and InstrumentType context.
- Added VerificationReadService and read mapper.
- Added VerificationListRead API contract.
- Added authenticated GET /verifications/.
- Existing GET /verifications/{verification_id} and all lifecycle mutation contracts remain unchanged.
- Added focused Application and API tests for the list read slice.

### Frontend

- Added Verification list DTO/model, mapper and React Query hook.
- Added /verifications page with:
  - search across order/customer/instrument/type/serial/status/result;
  - status filter;
  - result filter;
  - verification/order navigation;
  - verification date, order, customer, instrument, type, status, result and validity columns.
- Added «Поверки» to the authenticated application navigation.
- Existing /verifications/:verificationId detail route remains unchanged.

### Confirmed design boundaries

- The list is a read-only projection and does not change Verification lifecycle or business rules.
- Search/filtering is client-side in this first slice; no speculative pagination or server-side query contract was introduced.
- Cancelled and archived records remain available to the general list; hiding cancelled records remains specific to the OrderItem presentation rule.
- No Arshin provenance field was invented.

### Local validation required next

Backend:
- focused Verification read/Application/API tests;
- Ruff check;
- Ruff format check.

Frontend:
- npm run typecheck;
- npm run build.

Browser review after local validation:
- /verifications;
- search and status/result filters;
- navigation to Verification detail;
- navigation to source Order;
- cancelled/archived rows remain distinguishable and do not appear as active work.

No production deployment or backend restart is part of this stage.

## General Verification Page — validation correction — 2026-11-15

User-local validation exposed an incomplete dependency wiring change in the first Verification list slice:

- get_verification_read_repository was correctly defined in core/dependencies/repositories.py, but its import was missing from core/dependencies/services.py.
- Ruff also identified formatting/import-order issues in the new read model, read service, and API test.

Corrected in GitHub:
- services.py now imports get_verification_read_repository.
- New Python files/tests were formatted to project Ruff conventions.
- No business/API contract change was made.

The user should rerun the same backend focused test/Ruff commands. Frontend validation remains pending.


## General Verification Page — local validation checkpoint — 2026-11-15

User-local validation completed for the general Verification page implementation:

- Backend focused tests: **2 passed** (one existing warning).
- Backend Ruff check: **All checks passed**.
- Backend Ruff format check: **10 files already formatted**.
- Frontend `npm run typecheck`: passed after correcting nullable search values in `VerificationsPage.tsx`.
- Frontend `npm run build`: passed; Vite transformed 1319 modules.
- Follow-up UI adjustment: the general list now displays an explicit «В архиве» marker for archived rows, using the existing `archived` field. Commit: `8e6a0494dbc8fe99e86409d3801fbd3c64124da6`.
- After that adjustment, the user reran frontend typecheck and production build successfully (1319 modules transformed).

Remaining validation is browser review only:
- open `/verifications` and confirm list loading;
- test search and combined status/result filters;
- verify navigation to Verification detail and Order;
- confirm CANCELLED entries remain in the general list;
- confirm archived entries show «В архиве».

No production deployment, backend restart, or database migration was performed as part of this general-list stage.


## Verification list navigation — browser feedback correction — 2026-11-15

- Browser review confirmed that navigation from the general Verification list to Verification and Order details worked, but the detail pages did not return to the originating list.
- The list now adds the explicit `returnTo=/verifications` context to both Verification and Order links.
- Verification detail accepts the exact `/verifications` return target as well as the existing `/orders/*` source-order return path. Direct/legacy URLs still fall back to `/orders`.
- Order detail accepts only the exact `/verifications` return target; all other entry points continue returning to `/orders`.
- No lifecycle, archive, backend, or database behavior changed.
- Commits: `f364e90`, `8b77438`, `afabdf2`.
- Local frontend typecheck/build and browser revalidation are pending.
- Archive state remains a read-only existing flag. No archive transition/action or business rule has been implemented; that requires a separate decision.


### Local validation — return navigation correction

- User pulled commits through `dbe11f2`.
- Frontend `npm run typecheck`: passed.
- Frontend `npm run build`: passed; Vite transformed 1319 modules.
- Browser revalidation of the three return-navigation paths remains pending.


## Verification list sorting checkpoint

- Browser review confirmed all three return-navigation paths: list → verification → list, list → order → list, and OrderItem → verification → source order.
- Added client-side multi-column sorting to the general Verification table, consistent with the existing Orders table interaction.- Sortable columns: verification date, order number, customer, instrument (name/type plus serial number), verification type, status, result, and valid-until date.
- Header click cycle: ascending → descending → inactive. Multiple selected criteria retain priority order and display their priority number.
- Dates use ISO values; order numbers use numeric-aware locale comparison. Missing result/valid-until values remain at the bottom in either direction.
- Sorting runs after the existing search and filters. No backend/API/database changes.
- Files: `frontend/src/features/verifications/model/verificationSorting.ts`, `frontend/src/pages/verifications/VerificationsPage.tsx`.
- Commits: `0482745`, `765cc1b`, `881e8a1`.
- Local typecheck/build validation is pending.
## Verification list sorting — local validation complete

Пользователь подтвердил после синхронизации `develop`:

- `npm run typecheck` — passed;
- `npm run build` — passed, Vite transformed 1320 modules;
- браузерная проверка трёх сценариев возврата из списка поверок ранее также прошла.

Сортировка общего списка поверок завершена. Ошибка `cd frontend` в терминале возникла потому, что команда была запущена не из корня репозитория; последующие npm-команды успешно выполнились из каталога frontend. Production deployment не выполнялся.

## Audit Trail and Domain Events — current-code analysis

Анализ выполнен по текущему `develop`, без изменения бизнес-кода.

### Persistent Audit Trail

Фактически существуют:

- immutable Application contracts: `AuditOperation`, `AuditRecord`;
- repository interfaces и SQLAlchemy implementations;
- persistence models `audit_operations`, `audit_records`;
- DI providers используют текущий SQLAlchemy session;
- миграция `9f2a6c4d8e10` защищает `audit_records` от UPDATE/DELETE;
- записи добавляются через `flush()`; commit/rollback остаётся ответственностью общего Unit of Work.

Подтверждённые места записи в Application services:

- Verification: create, start, cancel, approve, reject и correction use cases (требуется отдельная проверка полного набора методов/записей);
- Order: register; create/update/item mutations пока не пишут Audit Trail;
- Repair: complete; create/start/cancel пока не пишут Audit Trail;
- Diagnostic: complete; create/set_recommendation пока не пишут Audit Trail.

Другие mutation services (Customer, Organization, Device, User administration, Warehouse, Workflow и др.) требуют отдельной полной инвентаризации; наличие Audit Trail в них не предполагается.

### Domain Events

- `DomainEvent` несёт отдельные `event_id`, `occurred_at`, optional `operation_id`.
- `Order.register()` создаёт `OrderRegistered`.
- `SqlAlchemyUnitOfWork.commit()` сначала коммитит DB transaction, затем собирает события агрегатов и отправляет их в in-memory `EventDispatcher`.
- `operation_id` добавляется к событию после commit; событие не сохраняется в БД.
- В текущем `EventDispatcher` нет persistence/read API. В проверенных DI и application wiring не обнаружена регистрация постоянных event handlers.
- Следовательно, Domain Events нельзя использовать как исторический источник для административного журнала. Для истории доступен persistent Audit Trail; Domain Events выполняют отдельную post-commit coordination/notification роль.

### Missing admin read/UI surface

- В текущих backend routers и `main.py` нет Audit read router/endpoint.
- Для Audit нет read repository contract, read model, query service или API schema.
- Во frontend нет Audit feature/page/route/navigation item.
- Текущий frontend admin-only route существует для `/users`; это подтверждённый пример, но правила доступа к будущему Audit endpoint должны быть закреплены на Application/API границе, не только скрытием ссылки.
- Текущие Audit infrastructure tests проверяют преобразование и `add/flush` через mock session; read/query tests отсутствуют, поскольку read side не реализован.

### Design constraints for the next slice

- Административный журнал должен читать `audit_records` (и при необходимости join `audit_operations` / User), а не пытаться показывать ephemeral Domain Events как сохранённую историю.
- Не менять append-only records и не вводить UPDATE/DELETE.
- Не создавать event persistence или outbox без отдельного бизнес/архитектурного решения.
- До реализации нужно определить минимальный список полей/фильтров и подтвердить authorization policy для чтения журнала.
- Обнаружено расхождение формата `entity_type`: Verification writes `"Verification"`, другие проверенные области используют lowercase (`"order"`, `"repair"`, `"diagnostic"`), тогда как Audit Trail documentation задаёт стабильные lowercase identifiers. Исторические записи не переписывать; нормализацию применять только к новым writes после согласования.
- `AuditOperation.initiated_by` и `AuditRecord.actor_id` сейчас обязательные UUID; описанная в документации поддержка system/background actor пока не реализована в контрактах.

Current status:
- Audit persistence foundation: COMPLETE.
- Transactional writes: PARTIAL, limited to inspected use cases.
- Domain Events: in-memory post-commit dispatch; no persistent event history.
- Audit read/query: NOT IMPLEMENTED.
- Admin Audit UI: NOT IMPLEMENTED.


## Audit Trail — backend read API implementation — 2026-11-15

Implemented the first read-only backend slice for the administrative Audit Journal on `develop`.

### API

- Added `GET /audit/`, protected by authentication and the existing first-login password-change guard.
- Application `AuditReadService` enforces `UserRole.ADMIN` with the established `require_role` policy. Non-admin users are rejected before the repository is queried.
- The response is paginated: `items`, `total`, `limit`, `offset`; limit is constrained to 1–200.
- Filters: inclusive `occurred_from` / `occurred_to`, `actor_id`, exact `action`, exact `entity_type`, and `operation_id`.
- Invalid date range (`occurred_from > occurred_to`) returns HTTP 422.
- Records are ordered newest-first by `occurred_at`, then `id` for stable pagination.
- The read projection joins the actor and operation initiator to current User rows. UUIDs remain present even when a related User row cannot be resolved; display names are nullable.

### Architecture and boundaries

- Added Audit domain read model/repository contract, Infrastructure SQLAlchemy read repository, Application query service/mapper, API schema/router, and DI providers.
- Registered the router in `app/main.py`.
- Added focused Application tests for ADMIN authorization, projection mapping, and filter forwarding.
- No database migration or write-path change.
- No Domain Event persistence; this API reads only `audit_records` and its existing `audit_operations` metadata.
- Audit records remain append-only; the read API has no mutation operations.

### GitHub implementation commits

- `e1a6447` through `6f9f40d` — read model, repository, service, schema, router, DI, registration, tests, and import cleanup.
- Latest code still requires local backend validation: focused pytest, Ruff check, and Ruff format check. Do not proceed to frontend integration until those checks pass.

Current stage:
- Audit persistence: existing.
- Audit read API: IMPLEMENTED; focused pytest, Ruff check and Ruff format check passed locally.
- Admin Audit frontend: IMPLEMENTED on GitHub; frontend typecheck/build and browser validation pending.

## Audit Trail — frontend implementation checkpoint — 2026-11-15

Implemented the administrator-facing Audit Journal UI against the existing read-only `GET /audit/` API.

### Frontend

- Added Audit feature DTOs, API mapper, Axios query adapter and React Query hook.
- Added `/audit` page with date/time range, actor UUID, exact action, exact entity type and operation UUID filters.
- Added paginated newest-first records table showing timestamp, actor, action, entity type and entity UUID.
- Each row expands to show operation/record/entity/related UUIDs, initiator, reason and the raw structured `changes` payload.
- Registered `/audit` with `RequireAuth adminOnly`; added the navigation item for ADMIN users.
- Backend Application authorization remains authoritative; frontend route guard is only a UX boundary.
- No Audit write behavior, Domain Event persistence, schema or database changes.

### GitHub commits

- `1b7426d` — audit frontend model and DTOs.
- `1498981`, `007ad7f`, `e11caae` — mapper, API adapter and query hook.
- `35f1631` — Audit Journal page.
- `2046d33` — admin-only route.
- `6606a6d` — admin navigation item.
- `17fd6db` — stable React row keys and typed filter field.

### Local validation required

Run frontend typecheck and production build after pulling `develop`. Then review `/audit` in the browser as an administrator: initial list, each filter, pagination, expanded details, empty/error states, and non-admin redirect behavior.

No production deployment or backend restart is part of this stage.

## Audit Journal — human-readable actor filter — 2026-11-15

- Browser review by the user confirmed the ADMIN page load, filters, pagination, expanded details and empty state. Non-ADMIN browser access was not independently tested; it is provisionally accepted based on the backend Application authorization test and route guard.
- User preference: operate on human-readable names rather than UUIDs wherever the data model supports it.
- Audit actor presentation no longer appends UUIDs to the table/initiator labels. UUID remains available in expanded diagnostic details.
- Replaced the frontend actor UUID filter with a free-text search by username or full name. Backend query uses case-insensitive partial matching against the current User row; the legacy actor_id API filter remains available for exact technical queries.
- Audit entity references are polymorphic (entity_type + entity_id) and existing entity types are historically inconsistent. There is no universal entity display-name field or confirmed resolver in the current read contract, so entity UUIDs remain explicit for now; do not guess names from arbitrary changes payloads. A follow-up can add type-specific display projections after inventorying actual audited entity types and their name fields.
- Focused backend test and frontend typecheck/build are required after pulling the change. No audit write path, migration, or Domain Event behavior changed.



## Audit Journal — human-readable entity names — 2026-11-15

- Extended the read-only audit projection with `entity_display_name`; no audit records or write paths are changed.
- Existing entity types are handled exactly as currently stored: `order`, `Verification`, and `repair`. Historical values are not normalized or rewritten.
- Orders display as «Заказ № N». Verification and repair records display the operation type plus the linked order number and, when available, the instrument serial number.
- The projection uses optional joins to current Order, OrderItem, Verification, Repair and Instrument rows. Missing/deleted/unrecognized entities produce a null display name; the UI shows a neutral «Неизвестный объект» fallback.
- The entity UUID remains in the expanded technical details. No schema migration, write-path change, or Domain Event persistence was introduced.
- Backend focused service test now checks mapping of the display name. Local backend tests/Ruff and frontend typecheck/build remain required after pulling `develop`.
- The next separately scoped improvement is the Users administration page: distinguish employee full name from login and assess adding phone number, position, and a more usable employee list/detail presentation. No Users implementation is included in this audit change.



## Users Administration — employee profile — 2026-11-15

Implemented employee identity/contact details separately from login credentials and system authorization.

### Existing model findings

- The `users.full_name` database column already existed, but it was not represented in the User Domain entity, UserMapper, User administration schemas, or frontend DTO/page. The current UI therefore presented `username` as the person's name.
- The existing account role is an authorization role (`admin`, `operator`, `metrologist`, `technician`, `warehouse`), not an employment position.
- Added optional `phone` and `position` columns; legacy accounts remain valid with nullable employee profile fields.
- The new Alembic migration `c4e8a1d7b260` follows the current GitHub migration head `f7c2a9e4b610`.

### Backend

- Extended User Domain entity and SQLAlchemy mapper with `full_name`, `phone`, and `position`.
- User creation now accepts required full name plus optional phone and position; username remains a separate login credential.
- Added administrator-only `PATCH /users/{user_id}/profile` for updating employee profile fields, including inactive/archived accounts. It does not change role, password, sessions, or account status.
- User read/create/password-reset responses include employee profile fields.
- Added focused Application, API-router, and repository-mapping tests.
- Existing account lifecycle and last-active-administrator safeguards remain unchanged.

### Frontend

- User creation form now distinguishes ФИО, login, phone, employment position, and system role.
- Employee table shows full name with login beneath it, phone, position, system role, and account status.
- Added text search by full name, login, phone, position, and role.
- Added an employee-details dialog for editing ФИО, phone, and position. Login and authorization role remain separate controls.
- Existing password reset, activate/deactivate, archive/restore, and last-admin safeguards remain available.

### Validation

- Local backend tests, Ruff, frontend typecheck/build, and browser review are pending after pulling `develop`.
- Do not run the Alembic migration or deploy/restart production until the user has reviewed the changes and explicitly proceeds with the required local/database validation.

## Instrument–Site controlled reassignment checkpoint — 2026-11-15

- Current `develop` base: `d3018c07f8defce6e9aa4ecb303accf23dc1b4b5`.
- Existing baseline confirmed before implementation: `Instrument.customer_id` is required, `site_id` is nullable, the ORM uses a composite foreign key to enforce matching Site/Customer ownership, and Device creation already validates the same rule in Application.
- Added a dedicated `DeviceSiteAssignmentApplicationService` and `PATCH /devices/{device_id}/site` use case. The regular Device update contract remains unchanged and cannot move an instrument between Sites.
- A Site reassignment or clearing the Site requires a nonblank reason. A target Site must exist and belong to the same Customer as the Instrument.
- The change and its audit operation/record are persisted through the same Unit of Work. Audit action: `instrument.site_changed`; entity type: `Instrument`. The immutable record captures old/new Site IDs and names, actor, timestamp, and reason. Existing administrator-only Audit Trail query exposes this history; no separate history table or Alembic migration is needed.
- Reassigning to the already assigned Site is a no-op and does not create an audit record.
- Added Application and API regression tests, including cross-Customer rejection, clearing Site, reason validation, audit payload, and authenticated/CSRF route requirements.
- Backend implementation is on branch `feat/device-site-assignment-history`. Local pytest/Ruff validation is pending.
- Frontend controls for this operation are not part of this backend slice and remain a separate stage.

### Instrument–Site reassignment — local validation complete — 2026-11-15

Пользователь синхронизировал ветку и подтвердил локальную проверку backend:

- Полный `pytest -q`: **377 passed, 2 skipped**.
- Scoped `ruff check` по 10 файлам PR: **All checks passed**.
- Scoped `ruff format --check` по тем же 10 файлам: **10 files already formatted**.
- Зафиксированы 21 предупреждение, не относящиеся к этому изменению: Starlette TestClient/httpx deprecation и существующие вызовы `datetime.utcnow()` в PriceList.
- Ранее выявленные ошибки полного Ruff/format запуска находятся в неизменённых файлах; целевые проверки всех файлов PR проходят.
- Backend slice Instrument–Site reassignment локально валидирован. PR #38 остаётся открытым; merge и production deployment не выполнялись.

## Instrument–Site reassignment — backend merged and frontend slice implemented — 2026-11-15

### Backend

- PR #38 was squash-merged into `develop` as `cae51944f810bbb83af46fe77331cb046c728b8a`.
- This supersedes the earlier checkpoint text that described PR #38 as open. Backend local validation remains: 377 passed, 2 skipped; scoped Ruff and format checks passed for all PR backend files.

### Frontend implementation

- Work is on `feat/device-site-assignment-ui`, based on the merged `develop`.
- Added an API adapter for `PATCH /devices/{device_id}/site`, mapping the existing snake_case DTO through the current Device mapper.
- Added a React Query mutation hook that updates the Device detail cache and invalidates the Device collection.
- Added a dedicated Site assignment section to the existing Device card. It loads Sites for the Instrument's Customer, allows selecting an active Site or clearing the assignment, and requires a nonblank reason before enabling save.
- The currently assigned archived Site remains visible/selectable as the current value; other archived Sites are not offered as targets.
- Assignment remains separate from ordinary Device metadata editing. The backend is authoritative for Customer ownership, reason validation, and immutable audit recording.
- The existing admin Audit Journal remains the historical read surface; this frontend slice does not add a second history store or alter audit data.
- No backend, database, migration, or production changes are included in this frontend slice.

### Validation

- GitHub implementation is complete for the initial UI slice. Frontend `npm run typecheck`, `npm run build`, and browser review are pending local validation after synchronization.


### Frontend local validation — 2026-11-15

После синхронизации до `a56526746a0fc4bb76ee3a2d1b3639e4a0feb4a2` пользователь подтвердил:

- `npm ci` — успешно.
- `npm run typecheck` — успешно, ошибок TypeScript нет.
- `npm run build` — успешно, Vite преобразовал 1327 модулей.
- Осталось предупреждение Vite о bundle chunk размером около 896 КБ после минификации; сборку оно не блокирует.
- Browser review сценария изменения Site ещё не выполнен.
- На commit PR нет настроенных status checks (пустой список statuses).
- Production deployment и backend restart не выполнялись.


### Instrument–Site reassignment — UI behavior refinement — 2026-11-15

- Browser review confirmed scenarios 1–4: reassignment to another active Site with a reason, clearing the Site with a reason, updated assignment display, and the corresponding `instrument.site_changed` record in the admin Audit Journal.
- Review of the actual `DeviceCard` implementation identified that `DeviceSiteAssignment` was rendered in both view and metadata-edit modes.
- The Site assignment operation is independent from ordinary Instrument metadata editing: it has its own endpoint, mandatory reason, and audit record. Therefore the assignment control is now shown only in the card view mode; metadata-edit mode edits only Instrument fields.
- The archived-current-Site scenario remains unverified in the browser and is explicitly deferred. The implementation still retains the current archived Site in the available options while excluding other archived Sites.
- Frontend typecheck/build and a short browser regression check after this refinement are pending.
- No backend, database, migration, or production changes.


### Instrument–Site reassignment — final frontend validation — 2026-11-15

- После последнего изменения DeviceCard пользователь повторно подтвердил локальные `npm run typecheck` и `npm run build` — оба завершились успешно; Vite преобразовал 1327 модулей.
- Browser regression после изменения: сценарии 1–4 пройдены. Блок назначения Site виден в режиме просмотра, скрыт в режиме редактирования, сохранение обычных полей СИ не меняет Site, после выхода из режима редактирования блок снова виден.
- Проверка уже назначенного архивного Site остаётся отложенной.
- GitHub review PR #39: base `develop`, head `aef934e68f6a02a8aa3e01a0254505007f1c511c`, mergeable; review threads отсутствуют, submitted reviews отсутствуют. Между base и head 6 изменённых файлов.
- No backend, database, migration, or production changes. Production deployment and backend restart were not performed.


## Order detail — add-item form UX refinement — 2026-11-15

- Current base: `develop` at `a9bbca40f5b8bfaa6cf2d0f4ee607454f86b7d39`.
- Confirmed that the «Создать новое СИ» action in `DeviceSelector` and the «Создать карточку СИ» action in `AddOrderItemButton` both opened the same `CreateDeviceForm` with the same entered serial number. They were duplicate entry points, not separate use cases.
- Removed the duplicate parent-level button and its callback/state plumbing. Kept one «Создать новое СИ» action inside `DeviceSelector` and moved it above the Autocomplete field so the expanded suggestions popper cannot cover it.
- Preserved existing safeguards: creation is disabled while the Instrument list is loading, when the serial is empty, when a matching Instrument already exists, and while a selected-Site search still needs expansion to all Sites.
- Made the Instrument Type selector responsive on narrow viewports and allowed the add-item form to use the available width while retaining its desktop max width.
- Frontend-only presentation change. No backend, database, API contract, migration, or production changes.
- Branch: `fix/order-page-device-selector-ux`. User confirmed frontend typecheck, build, and browser regression all passed.


## Order → Customer navigation — 2026-11-15

- Current base: `develop` at `5341e92217a81cd232074aecd6a3b7379bef8e0f` (PR #40 UX refinement merged; local typecheck/build/browser validation reported passed by user).
- On the order detail page, the customer name is now intended to be the navigation control: blue primary color, no permanent underline, underline on hover, visible keyboard focus. It links to the existing `/customers/:customerId` route and passes the originating order as an internal `returnTo` query parameter.
- Customer detail page validates `returnTo` against the internal order path shape before using it. Its back button returns to that order when opened from an order; direct customer navigation retains the existing «Назад к клиентам» behavior.
- No API, backend, database, or migration changes.
- Branch: `feat/order-customer-card-navigation`. Local frontend typecheck/build and browser navigation regression are pending.


## Device card save/cancel flow — 2026-11-16

- Implemented the first UI refinement from the user notes on branch `fix/device-card-save-cancel-navigation`.
- `DeviceCard`: «Сохранить» is enabled only when the form differs from the current Device data and required fields are valid.
- `DeviceCard`: «Отмена» restores the current Device form state, exits edit mode, and calls the navigation callback without saving.
- `DevicePage`: removed the separate «Назад» button. Both successful save and cancel now use the existing caller-return navigation: `returnToOrder` returns to the originating order; otherwise the existing browser-history fallback is used.
- No backend, API, database, migration, or production changes.
- Local frontend typecheck/build and browser regression are required after synchronization.

## Order — quick Site creation — 2026-11-16

- Current base: `develop` at `57d809d0fd371b1d3d367dfaa4d6e00d10fd6f4a`.
- Confirmed existing backend contract: authenticated/CSRF-protected `POST /sites/`; `SiteApplicationService.create` checks the Customer exists and allows OPERATOR/ADMIN. No backend/API/DB change is needed.
- Reused the existing frontend `createSite` API adapter, `useCreateSite` mutation, Site DTO/mapper and `SiteForm`.
- Added «Создать объект» to the Site filter in the Order item selector. The dialog creates the Site for the current Order Customer and updates the corresponding React Query cache so the new Site is immediately available in the filter.
- Creation errors are displayed in the dialog; closing is disabled while the request is pending.
- No permanent Instrument–Site assignment is performed by this flow. Binding a newly created Instrument to a known Site remains a separate task.
- PR #43 merged as `9d2b7784b7eb4b3222cea1a5ab9db4449322cb6e`. User confirmed local typecheck/build and browser scenarios 1–5 passed.
- No backend, database, migration, or production changes.

## Order — create Instrument in Site context — 2026-11-16

- Base includes quick Site creation from PR #43, merged to `develop` as `9d2b7784b7eb4b3222cea1a5ab9db4449322cb6e`.
- Confirmed current frontend `createDevice` adapter already sends optional `site_id`; backend `DeviceCreate`, `CreateDeviceCommand`, and `DeviceApplicationService.create` already validate Site existence and Customer ownership and persist the binding. No backend/API/DB change is required.
- New Instrument creation is now opened in a dialog instead of replacing the Order item form. DeviceSelector remains mounted, preserving selected Site, serial search text and other Order item fields.
- When exactly one Site is selected, its ID is passed into `createDevice`; the dialog explicitly shows the target Site. When no Site is selected, the new Instrument remains unassigned. When multiple Sites are selected, creation is disabled until one Site is selected.
- After successful creation, the returned Instrument is selected in the still-open Order item form; the user can immediately add the Order item. Site created from the same selector is automatically selected.
- Existing Instrument on another Site is not reassigned automatically. Existing controlled Site reassignment remains the only way to move it, with reason and audit.
- Added a dialog for creating a missing Instrument Type without unmounting the Order item form.
- Branch: `feat/order-device-creation-site-context`. Local frontend typecheck/build and browser regression are pending.
- No backend, database, migration, or production changes.


### Order — separate Instrument Type from Order group — 2026-11-16

- User confirmed frontend typecheck, production build, and browser scenarios for PR #44 passed.
- Browser review found that after creating a new Instrument, the Order form's «Группа СИ» field was also populated with the new Instrument's type. This was caused by reusing the Order item's `instrumentTypeId` state for the created Instrument's type.
- Removed only the assignment that copied `device.instrumentTypeId` into the Order group field. The newly created Instrument remains selected in the Order item selector; the «Группа СИ» value is preserved and is not populated as a side effect.
- Follow-up local typecheck/build and a focused browser regression (create Instrument from Order; verify it is selected while «Группа СИ» remains unchanged) are required before merging PR #44.
- Next proposed product stage: a dedicated, reusable Site directory page, analogous to the Customers page, with search, create/edit and Customer association; assess Excel import or bulk transfer after inspecting the actual Site model, API and existing import capabilities. Sites already exist in the database, but no import contract or spreadsheet format is assumed.
## Site directory — initial frontend slice — 2026-11-16

- Base: `develop` at merge commit `44f555059fed3c2317aa6f1770a3c529b18eed14` (PR #44).
- Read the current Site domain entity, repository interface/implementation, Application service, API router/schema, ORM model, frontend Site feature, Customer list/form/page, router, and AppShell.
- Confirmed existing backend contracts: `GET /sites/` returns all Site records; `POST /sites/` creates a Site with `customer_id`, `name`, and `address`. The Application service checks Customer existence and requires OPERATOR/ADMIN for creation. No backend or database change is needed for this initial directory slice.
- Added a dedicated `/sites` page with search across Site name, address, and Customer name; list columns show Site, address, Customer link, and active/archive status.
- Added `/sites/new` with active Customer selection and reused the existing `SiteForm` / `useCreateSite` flow. Successful creation invalidates global and per-Customer Site queries.
- Added the Site directory entry to the authenticated navigation.
- Backend currently has no Site update use case or update endpoint. Editing Site name/address is therefore explicitly deferred to a separate backend Application/API/test slice; Customer ownership must not be editable through ordinary Site editing.
- Excel import is not included. No spreadsheet has been supplied, and no existing import flow was confirmed. Inspect the actual workbook and define matching/duplicate behavior before implementing import.
- Branch: `feat/site-directory`.
- Frontend typecheck, build, and browser validation are pending local validation after synchronization.
- No backend, database, migration, or production changes.
### Terminology normalization — 2026-11-16

- Standardized user-facing terminology for the Site entity to `узел` / `узлы` across the Customer card, Site creation form, Device form, Order Site selector/filter, and instrument-creation dialog.
- Replaced legacy labels `площадка` and `объект` in these Site-related flows. Domain/API identifiers (`Site`, `site_id`, `siteId`) remain unchanged.
- User confirmed local checks and browser scenarios 1–5 passed before this terminology-only adjustment. Re-run frontend typecheck/build and a short browser smoke check after syncing the updated branch.


### Site terminology — Order selector follow-up — 2026-11-16

- Completed terminology normalization missed two helper/error messages in the Order item selector. Replaced `площадки` with `узлы` and `Объект будет создан` with `Узел будет создан`.
- No behavior, API, domain, or database changes. User confirmed the initial directory browser scenarios 1–5 passed; terminology-only local smoke check remains after synchronization.

- A follow-up review of the Instrument card found the same legacy wording in `DeviceSiteAssignment`; its title, current-value label, selector, empty option, error/success messages now consistently use `узел` / `узлы`.


### Order Instrument selector layout — 2026-11-16

- Moved `Создать новое СИ` from above the Instrument autocomplete to the right of the `Средство измерений` input, matching the adjacent `Все узлы` / `Создать узел` control pattern.
- Set the Autocomplete flex item minimum width to `20ch`, preventing the serial-number input from collapsing below approximately 20 characters when sharing a row with the create button. On narrow screens the controls continue to stack vertically.
- Create-button availability and serial-number/Site assignment behavior remain unchanged.
- User confirmed the previous checks passed. Local typecheck/build and browser alignment check for this width refinement are pending.

## Site directory — merged and production deployment pending — 2026-11-16

- PR #45 `Add dedicated Site directory` was squash-merged into `develop` as `d48b4c677f56e3277440a29050ff5c1f1eae4330`.
- Includes the global Site directory, search by name/address/Customer, Customer association, create flow, consistent UI terminology `узел/узлы`, and Order Instrument selector layout with a `20ch` minimum width.
- User confirmed local frontend typecheck/build and browser behavior, including the final width refinement, passed.
- GitHub Backend CI for PR head `a8a7855259fbb2de859344abc4e886a945f94baf` completed successfully.
- Frontend-only change: no backend/API/database/migration changes. Production deployment is explicitly requested and remains pending local deployment via `frontend/scripts/deploy-production.sh`; no backend restart is required.


## Customer card — known Site and Instrument overview — 2026-11-16

- Extended `frontend/src/pages/customers/CustomerPage.tsx` to show the Customer's registered Sites and known Instruments grouped by their current `siteId`.
- Instruments without a Site association are shown in a separate section. Instrument names link to their existing detail routes.
- The page reuses the existing `GET /devices/` read contract and filters by `customerId`; no backend, API, database, migration, or authorization changes.
- The UI explicitly states that registered Instruments are not necessarily the complete physical composition of a Customer or Site. An empty registered list is not presented as proof that no physical Instruments exist.
- Site detail navigation is not added because no frontend Site detail route exists yet. A separate Site card/detail slice remains future work.
- Local frontend `npm run typecheck` and `npm run build` passed after synchronization; browser scenarios passed, including Customer → Instrument → Customer navigation.


### Customer → Instrument → Customer navigation context — 2026-11-16

- Browser validation of PR #46 confirmed the direct flow Customer → Instrument → Customer.
- Follow-up exposed a nested-context gap: when Customer was opened from an Order, opening an Instrument and returning to Customer discarded the Customer page's own `returnTo` Order parameter. The Customer back action then fell back to the Customer directory.
- Customer Instrument links now pass the complete safe return path, including the originating Order when present. DevicePage accepts only the existing internal Order path or a Customer path with a validated encoded Order return path.
- The intended chain is preserved: Order → Customer → Instrument → Customer → Order. Direct Customer navigation still returns to the Customer directory.
- Frontend-only navigation refinement; no backend, API, database, migration, or production changes. Local typecheck/build and browser regression passed.


## Site detail page — PR #47 browser validation — 2026-11-16

- Added read-only Site detail route `/sites/:siteId`, showing Site information, its Customer, and registered Instruments associated through `siteId`.
- Browser scenarios confirmed: Site directory → Site detail; Customer → Site → Customer; Site → Instrument → Site; and Order → Customer → Site → Instrument → Site → Customer → Order.
- Scenario for a Site with no registered Instruments and an archived Site could not be exercised in the current local test data/environment. This remains unverified and must not be treated as passed.
- Local frontend `npm run typecheck` and `npm run build` passed after synchronizing `feat/site-detail-page`.
- Frontend-only change. No backend, API, database, migration, authorization, or production changes.
- PR #47 was squash-merged into `develop` as `d19dc1dac52d0d0f996a31733a92160a06d7f18a` on 2026-11-16. Production deployment was not requested or performed.


## Business rules — Order issue and notifications — 2026-11-16

- Recorded the confirmed Order completion and partial issue rules, including whole-Site batches and default joint issue of Instruments without a Site, in `docs/business/ORDER_ISSUE_AND_NOTIFICATIONS.md`.
- Partial issue of Instruments without a Site may be agreed with the Customer; a separate formal approval record is not mandatory, and an Order comment is usually sufficient. A reminder may be used when follow-up control is needed.
- Reminders are a cross-cutting business capability for deadlines and notifications to employees/customers; mailings are a related but distinct delivery concern.
- The document explicitly separates confirmed business rules from unverified implementation status. The current GitHub review did not find a dedicated reminder/scheduler/mailing implementation; existing in-memory Domain Events are not equivalent to that capability. Historical requirements may exist outside current repository documentation.
- Before designing reminders or notification delivery, recover prior requirements and inspect actual current code. Do not create a duplicate subsystem or assume the feature was cancelled.
- This document is the durable business checkpoint; consult it when working on Order lifecycle, issue/return, reminders, deadlines, notifications, or mailings.


## Historical plan audit — Step 33: reporting, analytics, quality — 2026-11-16

- Added `docs/checkpoints/2026-11-16-step-33-reporting-analytics-quality.md`.
- The checkpoint preserves the historical Step 33 plan and distinguishes it from the actual implementation found in `develop` at `96e51f3bb844a736d9125e6bcb34f48b704f24b8`.
- Current code contains source data for Orders, Verifications, Repairs, Diagnostics, Warehouse, Users, Price Lists and Audit Trail, but the audit did not find a dedicated reporting/export/dashboard module, a Quality Management register, a complete finance model, or personal task workload/time tracking.
- Existing source data does not automatically make every proposed metric reliable. The checkpoint records dependencies and data-quality limitations for order duration, employee workload, instrument failure frequency, repair fault analytics, repair costs, and revenue/profitability.
- Audit Trail is not a substitute for a Quality Management process; Price Lists are not evidence of actual revenue or payments.
- No application code or business behavior was changed. Historical requirements remain open/partially implemented as classified in the checkpoint; absence from the inspected code is not cancellation.
- The next historical stage is Step 34 (integrations/import-export/operational infrastructure). It has not yet been audited.


## Historical plan audit — Step 27: Verification — 2026-11-16

- Added `docs/checkpoints/2026-11-16-step-27-verification.md`.
- The checkpoint records the historical Step 27 requirements and compares them with the actual code in `develop` at `1cc7d6738cf261ef3f74adfaa92154ca79294271`.
- The basic Verification aggregate, OrderItem/Instrument binding, CREATED → IN_PROGRESS → DECIDED lifecycle, suitable/unsuitable decisions, validity/reason invariants, audit integration, and frontend list/detail/actions are implemented.
- Later architecture documents refine the original plan: Verification is a process aggregate; method-specific evidence and evaluation must support the decision; Method/MethodVersion/MethodVariant remain distinct from actual Verification execution; insufficient data is not an unsuitable result.
- Current implementation does not yet persist method-specific operations/measurements/calculations, verification tools, or direct Verification document links/generation. Methodology persistence exists in multiple incomplete forms; Verification still stores an optional methodology string.
- An ArshinExport persistence model exists, but the old per-record export flags were explicitly removed by migration `c5ce4959d90d`. The audit did not find a current Arshin export service/API/XLSM generation/eligibility workflow. The existing `docs/modules/arshin.md` describes intended behavior, not proof of implementation.
- No application code, database schema, or API behavior was changed. Consult the Step 27 checkpoint before further Verification, methodology, document, or Arshin work.
- Historical steps 28, 29 and 31 remain to be supplied/analyzed; Step 34 is also pending.


## Historical plan audit — Step 28: Documents, Instrument passports and duplicates — 2026-11-16

- Added `docs/checkpoints/2026-11-16-step-28-documents-passports.md`.
- The checkpoint compares the historical Step 28 plan with the actual `develop` implementation at `9ffdae1a6bfffaf5a4617246fc479b0b967e1661`.
- Current code has only basic ORM models: `Document` (optional Order/template links, name, file_path, comment, inherited archive flag) and `DocumentTemplate` (name, type string, version label, optional template path/description).
- No dedicated Document domain/Application/API/frontend workflow, Instrument passport model, Instrument↔Document association, duplicate relationship/reason model, document instance version history, or dedicated file-storage capability was found in the inspected tree.
- Existing `InstrumentLabel` is for QR/barcode/DataMatrix identification and is not a passport/document record.
- Immutable Audit Trail is available as a general traceability foundation, but does not store binary document versions or duplicate/version relations.
- The checkpoint records key distinctions for future design: document type vs instance vs binary file vs revision vs relation vs business association; passport duplicate as a new issuance preserving original history; verification documents linked to a specific Verification; methodology normative documents linked to Method/MethodVersion and selected by Instrument Type/modification/production period.
- No application code, database schema, API, or frontend behavior was changed. Consult this checkpoint before implementing document management, passports, duplicates, or file storage.
- Historical Step 29 was supplied as a brief scope only (Diagnostics, Repair, recommendations, material consumption/warehouse link, repair/replacement proposals); its detailed plan and code audit are pending. Steps 28/29 must be considered alongside the existing Warehouse and Verification checkpoints.


## Historical plan audit — Step 29: Diagnostics, Repair and recommendations — 2026-11-16

- Added `docs/checkpoints/2026-11-16-step-29-diagnostics-repair.md`.
- The checkpoint compares the historical Step 29 plan with actual `develop` code at `bb0d3279de58528cb8c8c12ef0d38862317af36d`.
- Diagnostic and Repair aggregates already exist and are linked to OrderItem. Diagnostic supports conclusion and the controlled recommendation enum; Repair supports create/start/wait/complete/cancel. Both have basic APIs and detail pages; mutations are role-checked and completion writes Audit records.
- Diagnostic has no structured result/Defect/severity model or assigned employee/date. Repair has no direct Diagnostic link, operations, labor/performer records, or timestamps.
- Warehouse has stock/reserve/release/movement foundations, but no Repair-linked material requirements, issue-to-performer, consumption/write-off, or unused-material return workflow. Consult the Step 30 warehouse audit before any stock integration.
- Verification exists independently and preserves separate records, but Repair completion does not create or hand off to a new Verification. Any post-repair Verification requirement must be determined from the applicable Instrument/method/regulatory rules, not assumed for every repair.
- Price lists exist for service prices, but commercial proposals, customer acceptance, discounts, replacement offers, invoices/payments, and financial accounting were not found in the inspected paths. Consult Step 33 for finance/reporting limits.
- The checkpoint records boundaries between Diagnostic, Repair, Verification, Order, recommendation, customer approval, stock lifecycle, and commercial proposal; no application code changed.
- Historical Step 29 is now supplied and audited. Historical Step 31 supplied and audited; see `docs/checkpoints/2026-11-16-step-31-finance-commercial-offers.md`. Step 34 remains pending.


## Step 31 — Финансы и коммерческие предложения (2026-11-16)

- Проведён GitHub-аудит фактического `develop` на `b1ddeea2ce9fcaecbfe04146f80438a5fabe9245`; код приложения не изменялся.
- Существующий `price_list` реализован частично: DDD/ORM/API есть, но версии/история цен, расчёт, правила Organization и коммерческие предложения отсутствуют.
- Обнаружен разрыв persistence: `PriceListMapper` не преобразует `items` между ORM и Domain; API read schema также не отдаёт позиции. Нужна отдельная проверка SQLAlchemy repository и интеграционные тесты.
- Order связан с Customer, но не с Organization-плательщиком; это соответствует правилу выбирать Organization в финансовом/документном контексте, не делая её обязательной при приёмке.
- Diagnostic Recommendation не создаёт Repair/КП автоматически; Repair не содержит операций, трудозатрат и материалов; складской контур не связан с потреблением в Repair; отдельная продажа материалов отсутствует.
- Подробный аудит, статусы и открытые решения: `docs/checkpoints/2026-11-16-step-31-finance-commercial-offers.md`.
- Следующий этап: согласовать минимальный коммерческий сценарий и правила фиксации цен до разработки Pricing/CommercialOffer.


## Продуктовое направление — контрольная панель

Актуальная и принятая формулировка направления находится в `docs/PROJECT_V2.2.md`. Детализация мониторинга и план аудита — `docs/architecture/CONTROL_PANEL_AND_PROCESS_MONITORING.md`. Для текущего статуса и следующих шагов руководствоваться разделом «Основа проекта Сфера v2.2» ниже.


## Основа проекта «Сфера» v2.2 — принята 2026-11-17

Текущая продуктовая основа проекта: `docs/PROJECT_V2.2.md`.

Главная концепция: единая контрольная панель организации — основной экран пользователя и общий уровень наблюдения за всеми процессами. Заказ остаётся важной самостоятельной бизнес-сущностью, но не является контейнером всей функциональности и не отвечает за мониторинг предприятия.

Контрольная панель показывает два основных представления: состояние предприятия и ситуации, требующие внимания. Рабочие модули сохраняют владение своими данными, бизнес-правилами, состояниями и операциями. Панель агрегирует обзорные данные и ведёт пользователя к первоисточнику; она не подменяет доменную логику.

v2.2 — принятая целевая продуктовая концепция, а не описание уже реализованной функциональности. Следующий этап — инвентаризация фактических процессов, состояний, событий, read-side контрактов и пробелов наблюдаемости по коду. Механизмы мониторинга, задач, уведомлений и эскалации нельзя считать реализованными до отдельного аудита.

`PROJECT_CONSTITUTION.md` остаётся нормативной технической конституцией версии 1.1 и не изменяется автоматически при принятии v2.2. Baseline v1.0 сохраняется как исторически принятая основа предыдущего этапа.


## Контрольная панель — первый агрегирующий read-side — 2026-11-17

- Добавлен `GET /control-panel/overview` как read-only API общесистемной панели.
- Реализация соблюдает DDD/Clean Architecture: API router → Application query service → Domain repository contract → SQLAlchemy Infrastructure.
- PostgreSQL выполняет группировку и подсчёт непосредственно в БД: заказы, поверки по статусам/результатам, клиенты по признаку архивации, СИ по текущему статусу.
- Заказы и поверки учитываются без архивных записей; клиенты разделяются на активных/архивных; СИ учитываются все, включая архивные, как в исходном UI-срезе.
- Frontend DashboardPage использует `useControlPanelOverview`; полные списки заказов, поверок, клиентов и СИ для главного экрана больше не загружаются.
- Миграция БД не требуется. Endpoint подключён к общей защите бизнес-маршрутов от пользователей, не завершивших обязательную смену пароля.
- Application test покрывает расчёт агрегата; Infrastructure test добавлен для проверки группировок и фильтров. Последний Infrastructure test ещё не проходил локальную проверку после добавления.
- Локально подтверждены: `pytest -q` — 387 passed, 2 skipped; `ruff check .` — passed; после formatting-only commits пользователь подтвердил `ruff format --check .` — 567 files already formatted и `ruff check .` — All checks passed. Frontend typecheck/build passed; максимальный чанк около 207.6 kB.
- Следующий шаг: локально проверить новый Infrastructure test и полный backend suite, затем browser smoke test главной панели. До завершения проверки не выполнять production deployment.

## Order product items and stock relationship — business model checkpoint — 2026-11-28

- User confirmed that ordinary goods in an Order should be represented by a separate product line with quantity; e.g. 100 identical units are one line, not 100 OrderItems.
- Keep existing `OrderItem` for individual measuring instruments and their production operations. Target concept is `OrderProductItem` linked to the existing Material catalogue. This is a business concept, not yet an implemented class/table/API.
- Sale is an operation/action on the product line, not a separate top-level `Sale` entity for this scenario. Physical stock, reservation and issue remain separate warehouse facts.
- Order is not a warehouse. Warehouse remains the single source of truth for physical stock and aggregate reserved quantity by Warehouse + Material. A reservation must ultimately be traceable to the exact product line, warehouse and quantity; current movement `order_id` alone does not disambiguate multiple lines of the same material in one order.
- Original requested quantity must remain historically visible. Do not silently reduce it when there is a shortage or the customer declines to wait. Distinguish requested, customer-approved sale, sold, reserved, issued, cancelled-by-customer, impossible-but-unresolved and awaiting-decision quantities. Prefer deriving totals from immutable decisions/operations; any projection counters must be transactionally maintained.
- Shortage requires an explicit customer decision: receive available quantity, wait for the next supply, agree a substitute, or decline the missing quantity. A supplier/manufacturer closure or discontinued item is a recorded supply impossibility, not an automatic cancellation/closure of the customer obligation. No response is not consent.
- Record each decision with affected quantity, decision type, timestamp, employee, customer representative/contact where known, contact/confirmation method, reason and evidence reference where available. New decisions append history; they do not overwrite prior decisions. Existing document/file contracts must be inspected before adding evidence attachments.
- Sale quantity must not exceed the quantity agreed by the customer. Sale, reservation and physical issue are separate; sale does not imply issue. The precise rule on sale before receipt/reservation, payment and financial documents remains unresolved.
- Existing Warehouse facts from `docs/modules/warehouse.md`: WarehouseStock stores physical `quantity` and `reserved_quantity`; available quantity is their difference. Current movements are RECEIPT, ISSUE, RESERVATION, RELEASE and ADJUSTMENT (ADJUSTMENT creation rejected); TRANSFER and a dedicated RETURN type are not implemented. Existing warehouse movements can carry `order_id`, but no confirmed product-line reservation relation exists.
- Do not introduce supplier lot/batch tracking just to support quantity 100 on one order line. Physical supplier-lot tracking is outside current agreed scope.
- Product obligations must be resolved by issue or an explicit customer-approved cancellation/other resolution before the order is considered fully issued/closed. An impossible supply alone does not close the obligation. Exact effects on COMPLETED / ISSUED / CLOSED require a separate lifecycle decision; preserve the current instrument readiness implementation until that decision is made.
- Documentation added/updated: `docs/modules/order_products.md` and section 15 of `docs/modules/order.md`. No runtime code, API, database schema, migration, frontend or production state changed.
- Next: review the documented open questions, then perform a fresh code audit of Material/Warehouse/Order/Pricing/Document before defining the minimal domain and transaction contracts.


## Order product items — уточнение бизнес-правил — 2026-11-28

- Продажа товарной позиции может быть согласована с заказчиком до фактического поступления товара. Это коммерческое согласование не разрешает физическую передачу: передача возможна только при наличии доступного товара.
- Если передача не осуществляется сразу, фактически доступное количество резервируется под конкретную товарную позицию. Если товара нет, резерв не создаётся; поступление позже не резервирует товар автоматически.
- Оплата находится вне процесса продажи/склада: бухгалтерия передаёт сведения об оплате либо отдельно подтверждает факт оплаты. Технический интеграционный контракт и финансовые документы требуют аудита.
- Зависшая позиция требует явного решения: продолжить ожидание, согласовать отмену количества или замену. При замене создаётся новая товарная позиция; исходная позиция и история сохраняются, между позициями нужна прослеживаемая связь.
- Заказ нельзя закрыть, пока товарные обязательства не исполнены либо изменение, замена или отмена не согласованы с заказчиком и не зафиксированы. Невозможность поставки сама по себе обязательство не закрывает.
- Остаётся согласовать точное влияние товарных позиций на `COMPLETED` и `ISSUED`. Текущую готовность работ по СИ не менять до отдельного решения.
- Документы `docs/modules/order_products.md` и раздел 15 `docs/modules/order.md` уточнены. Runtime-код, API, схема БД, миграции, frontend и production не изменялись.


## Order product items — согласование влияния на жизненный цикл — 2026-11-28

- `COMPLETED` означает завершение и подтверждение производственных работ по СИ. Товарные обязательства сами по себе не блокируют этот статус.
- `ISSUED` означает, что все позиции заказа (СИ и товары) физически выданы либо невыполненное количество товара урегулировано зафиксированным решением заказчика об изменении, замене или отмене. Незарезервированный товар нельзя считать выданным.
- `CLOSED` допускается после исполнения всех обязательств либо фиксации согласованных с заказчиком изменений/замен/отмен. Если для заказа предусмотрена оплата, факт оплаты подтверждает бухгалтерия; продажа и выдача не являются подтверждением оплаты.
- Невозможность поставки сама по себе не закрывает обязательство. При замене создаётся новая товарная позиция, исходная сохраняется и связывается с новой.
- Текущую готовность работ по СИ не менять; проверки `ISSUED` и `CLOSED` будут спроектированы в рамках товарного контура.
- Документы `docs/modules/order_products.md`, раздел 15 `docs/modules/order.md` уточнены. Runtime-код, API, БД и frontend не изменялись.


## Order product implementation — actual contract audit — 2026-11-28

- Выполнен GitHub-only аудит Material, Warehouse, Order/OrderItem, PriceList, Document и связанных application/API/infrastructure/ORM контрактов на commit `9cbd5775caf3981bb3b64f7301396263e0e4ff7b`; runtime-код не изменялся.
- Material — базовый справочник name/article/unit/description/archive; цены и коммерческие атрибуты отсутствуют. get_all возвращает также archived записи.
- WarehouseStock хранит physical/reserved по Warehouse+Material; stock lock и UoW уже существуют. WarehouseMovement содержит только optional order_id, без order-line allocation; ISSUE может списывать свободный остаток без предварительного резерва. Нет RETURN/TRANSFER типов.
- Order содержит только OrderItem для СИ; OrderApplicationService разворачивает quantity в отдельные OrderItem quantity=1. Товарного контура нет. Enum включает ISSUED/CLOSED, но Domain Order на проверенном commit не содержит переходов выдачи/закрытия и соответствующих use cases.
- Readiness по-прежнему оценивает только requested operations и execution history OrderItem. Его не менять при проектировании товарных позиций.
- PriceList не является готовым источником цены для товара: PriceListItem ориентирован на service_code; mapper не маппит items; PriceListRead не включает items; версии/истории цен и snapshot не обнаружены. Application Service не использует UoW/role policy, API mutations требуют auth+CSRF.
- Document представлен только ORM-моделями Document/DocumentTemplate; отдельные Document domain/application/API workflow не найдены. Payment/invoice/accounting application/domain/API контуры в дереве backend не найдены.
- Подробный аудит и рекомендуемая последовательность: `docs/checkpoints/2026-11-28-order-products-contract-audit.md`.
- Следующий этап: определить минимальный доменный контракт товарной строки, append-only customer decisions, replacement lineage и allocation резерва; отдельно уточнить бухгалтерский input contract. Не начинать реализацию цен/оплаты/документов на предположениях.


## Order product items — выбор модели цены — 2026-11-28

- Пользователь выбрал поддержку обоих способов определения цены товарной позиции: цена из товарного прайс-листа либо ручной ввод сотрудником цены, согласованной с заказчиком.
- При подтверждении продажи фиксируется неизменяемый snapshot цены независимо от источника. Изменение прайс-листа не меняет ранее согласованную цену. Выбор цены сам по себе не означает продажу или согласие заказчика.
- Для цены из прайс-листа потребуется сохранять идентифицируемый источник/версию ценовой позиции; для ручной цены — признак ручного ввода и ссылку на подтверждение согласования. Минимальный состав snapshot, валюта и денежная точность должны быть определены при проектировании.
- Существующий PriceList не становится автоматически товарным прайс-листом: предыдущий аудит выявил service-oriented service_code, отсутствие mapper/read-model items и истории версий. Его нельзя подключать как готовый товарный источник без отдельной реализации.
- Обновлены docs/modules/order_products.md и раздел 15 docs/modules/order.md. Runtime-код, API, БД, миграции, frontend и production не изменялись.
- Следующий этап: определить минимальный доменный контракт товарной строки и истории решений, затем отдельно спроектировать товарный Pricing contract и транзакционные операции продажи/резерва/выдачи.


## Order product items — частичные продажи одной товарной строки — 2026-11-28

- Пользователь подтвердил, что одна товарная позиция может продаваться несколькими отдельными операциями. Пример: из 100 единиц сначала продаются 40, затем 60; исходная товарная строка остаётся одной.
- Каждая операция продажи фиксирует собственные количество, дату/время и неизменяемый snapshot цены с источником (товарный прайс-лист или ручная согласованная цена).
- Сумма количеств всех операций продажи не должна превышать количество, согласованное заказчиком. Если цена следующей операции отличается, требуется отдельное согласование с заказчиком; ранее зафиксированные snapshots не меняются.
- Обновлены docs/modules/order_products.md и раздел 15 docs/modules/order.md. Runtime-код, API, БД, миграции, frontend и production не изменялись.
- Следующий шаг проектирования: определить, как фиксируется согласованное заказчиком количество и как оно соотносится с несколькими продажами, резервами и выдачами.


## Order product items — согласованный режим частичного исполнения — 2026-11-28

- Первоначальное согласие заказчика может предусматривать отправку/выдачу товара частями либо ожидание наличия всего согласованного количества.
- Режим исполнения фиксируется как часть согласованных условий товарной позиции. При режиме частичного исполнения доступные количества можно продавать/выдавать отдельными операциями в рамках согласованных количества, цены и прочих условий без повторного согласия на каждую операцию. При режиме ожидания всего количества частичная передача запрещена.
- Изменение режима исполнения, согласованного количества, цены или иных существенных условий требует нового решения заказчика. Решения и подтверждения добавляются в историю; ранее выполненные операции и snapshots не изменяются.
- Документы `docs/modules/order_products.md` и раздел 15 `docs/modules/order.md` уточнены. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Order product items — несколько складов и логистика — 2026-11-28

- Одна товарная позиция может иметь резервы на нескольких складах; товарная строка остаётся единой. Резерв должен быть привязан к строке, складу и количеству.
- Выбор исполнения зависит от сроков и логистики: переместить товар на один склад, отправить несколькими частями с разных складов или ожидать полного количества в одном месте. Нельзя автоматически считать раздельную отгрузку согласованной только потому, что остатки есть на разных складах.
- Если логистический вариант меняет согласованные сроки, число отправлений, стоимость доставки или другие существенные условия, его предварительно согласуют с заказчиком и фиксируют решение.
- Межскладское перемещение — отдельная складская операция, не продажа и не выдача клиенту. Перемещение меняет распределение остатков между складами и не должно создавать двойной доступный остаток.
- Обновлены `docs/modules/order_products.md` и раздел 15 `docs/modules/order.md`; runtime-код и production не изменялись.


## Order product items — логистические расходы и открытые решения — 2026-11-28

- Пользователь уточнил, что порядок учёта дополнительных расходов на доставку/межскладское перемещение может определить руководство и/или бухгалтерия позднее, после развития и ввода соответствующих модулей в эксплуатацию.
- Сейчас не фиксировать правило, кто несёт расходы, включаются ли они в цену товара или отдельно предъявляются заказчику. Не делать предположений обязательными бизнес-ограничениями.
- Будущая модель приложения должна допускать отдельный учёт логистических расходов и их связи с заказом/логистической операцией, не изменяя задним числом snapshot согласованной цены продажи. Конкретные поля, маршруты согласования, роли и финансовые последствия определить после решения ответственных лиц.
- Общий принцип проектирования: подтверждённые процессы и факты фиксировать сейчас; гипотетические сценарии помечать как открытые вопросы/направления развития. Не проектировать полный процесс заранее без опыта эксплуатации и решений владельцев процесса.
- Обновлены `docs/modules/order_products.md` и раздел 15 `docs/modules/order.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Order product items — момент создания позиции — 2026-11-28

- Пользователь уточнил, что согласование с заказчиком предшествует добавлению товара в заказ. В `OrderProductItem` попадают уже согласованные номенклатура и количество; позиция не является предварительной заявкой, ожидающей первичного согласия.
- Исходное согласованное количество сохраняется. Условия исполнения могут позднее измениться из-за фактического наличия, закупок, сроков и логистических возможностей. Такие изменения не переписывают исходное согласование: они требуют отдельного согласования с заказчиком и append-only записи нового решения.
- Обновлены `docs/modules/order_products.md` и раздел 15 `docs/modules/order.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Order products — коммерческие предложения и дополнительные соглашения — 2026-11-28

- Первоначальный расчёт по прайсу является коммерческим предложением, в котором могут учитываться скидки и надбавки. Sfera может предлагать цену и условия, но не подменяет расчёты бухгалтерии и не подтверждает оплату.
- Если заказчик принимает предложение, работа ведётся по согласованным условиям. Цена может быть окончательно согласована заранее (в том числе при предоплате, после которой товар собирают или заказывают) либо оставаться ориентировочной при согласованном количестве; окончательную цену тогда уточняют перед оплатой.
- Обычно одно коммерческое предложение становится основанием одного заказа, но связь не является жёсткой 1:1.
- Дополнение или изменение уже согласованного заказа новыми товарами/комплектующими или СИ оформляется дополнительным соглашением. Оно фиксирует позиции, количество, условия, сроки и согласие заказчика; исходный состав и договорённости не перезаписываются.
- Дополнение может войти в текущий заказ с учётом стадии выполнения, наличия и влияния на сроки. Если требуется закупка/ожидание поставки или у дополнения самостоятельные сроки, предпочтительно создать отдельный заказ, связанный с исходным.
- Эти правила уточняют прежние предварительные формулировки о том, что цена товарной позиции всегда окончательно согласована до добавления в заказ и что приложение само фиксирует цену как готовую к продаже. Не считать цену из прайса автоматически окончательной или бухгалтерским расчётом.
- Обновлены `docs/modules/order_products.md`, раздел 15 `docs/modules/order.md` и `docs/AI_CONTEXT.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Order documents — приёмка, выдача и дополнительные соглашения — 2026-11-28

- Дополнение/изменение согласованного заказа подтверждается дополнительным соглашением. Пока достаточно сохранить само соглашение как документ, связать его с заказом и зафиксировать содержание изменений в истории; отдельная доменная сущность и самостоятельный workflow дополнительного соглашения не требуются.
- При приёмке СИ от заказчика должен оформляться акт приёма, фиксирующий факт и состав принятого имущества. Форма, реквизиты и подписание требуют проектирования.
- Выдача заказа сопровождается бухгалтерскими документами, включая УПД. Sfera должна учитывать связь документов с заказом и факт оформления/передачи, не подменяя бухгалтерские расчёты и учёт.
- При выдаче СИ по требованию заказчика необходимо выдать бумажное свидетельство о поверке. Это условный документный сценарий, запускаемый требованием заказчика; он не обязателен для каждой выдачи автоматически.
- Акт приёма, УПД и свидетельство о поверке — разные документы с разными основаниями и моментами формирования. Сквозные процессы пока не реализованы/не подтверждены; требуется отдельный аудит фактических Document/DocumentTemplate контрактов, шаблонов, нумерации, подписания, хранения, бухгалтерской интеграции и источников данных для свидетельства. Не предполагать, что свидетельство можно заменить распечаткой карточки результата поверки.
- Обновлены `docs/modules/order.md`, `docs/modules/order_products.md` и `docs/AI_CONTEXT.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Document module audit — 2026-11-28

- GitHub audit at `develop` commit `b936592ae4775e9554d6b2db16688f6aa88fe5e3` confirmed only basic ORM persistence: `Document` (optional order/template links, name, file_path, comment) and `DocumentTemplate` (name, string document_type/version, template_path, description). Both are in model_registry and initial migration.
- No Document domain/Application/repository/API/frontend workflow, document tests or dedicated file-storage adapter were found. `file_path` alone does not establish secure file storage.
- Current Document has no direct OrderItem/Instrument/Verification links. Current Verification stores result/decision facts but no certificate file or number. An order-level document link cannot identify the exact Verification for a paper certificate.
- Confirmed document requirements remain: acceptance act on receiving customer instruments; UPD and related accounting documents on order issue; paper verification certificate on customer request; additional agreement stored as a document linked to the order, without a separate agreement entity/workflow for now.
- Accounting calculations and payment confirmation remain the responsibility of accounting. The future UPD workflow must clarify whether Sfera stores documents prepared by accounting or exchanges data with its system.
- The certificate's authoritative source, legal form, printing/issue process and relation to a specific Verification require separate clarification. Do not assume a Verification result printout is sufficient.
- Detailed audit: `docs/checkpoints/2026-11-28-document-contract-audit.md`. Updated `docs/modules/document.md` and section 15.6 of `docs/modules/order.md`. No runtime code, API, database schema, migrations, frontend or production changes.


### UPD document-origin decision — 2026-11-28

- Для УПД допустимы два сценария: (1) бухгалтерия формирует документ в своей системе, сотрудник прикрепляет готовый файл к заказу в Sfera; (2) Sfera подготавливает данные, бухгалтерия формирует УПД в своей системе и возвращает его в Sfera.
- В обоих сценариях Sfera учитывает документ в контексте заказа, факт оформления/получения и передачу заказчику. Учёт оформления и передачи — общий результат, а не третий взаимоисключающий вариант.
- Не фиксировать единственный способ формирования или интеграции. Бухгалтерские расчёты и подтверждение оплаты остаются ответственностью бухгалтерии.


### Acceptance act — purpose and staged development — 2026-11-28

- Акт приёма СИ нужен прежде всего для доказуемой фиксации передачи приборов заказчиком и их получения сервисным центром. Он содержит перечень СИ, фактически принятых при конкретной передаче, и заверяется подписью(ями) участников передачи.
- Назначение акта — подтвердить состав принятого имущества и защитить стороны от последующих споров о потере/недостаче приборов. Нельзя формировать перечень только из планового состава заказа: он должен отражать фактически принятые СИ.
- На первом этапе достаточно сохранить подписанный акт, в том числе подготовленный вне Sfera и прикреплённый к заказу. В дальнейшем, если система приживётся и будет практическая потребность, можно добавить генерацию акта в Sfera по зафиксированному фактическому составу приёмки.
- Форма, реквизиты, состав подписантов и порядок подписания пока открыты. Генерация в Sfera не является обязательным условием первого этапа.


### Acceptance act workflow decision — 2026-11-28

- Целевой процесс: сотрудник принимает СИ, заносит фактически принятые приборы в заказ, формирует и распечатывает акт из заказа и передаёт его заказчику. После оформления и выдачи акта приёмка считается завершённой.
- Заранее подготовленный заказчиком список СИ не является обязательным условием. Источник перечня акта — фактически принятые и внесённые в заказ приборы, не весь плановый состав.
- Акт заверяется подписями участников передачи; точные форма, реквизиты и порядок подписания требуют отдельного проектирования.
- До реализации генерации/печати из Sfera сохраняется возможность прикрепить подписанный акт, подготовленный вне системы.
- Решение отражено в `docs/modules/document.md`, `docs/modules/order.md` (раздел 15.6) и `docs/checkpoints/2026-11-28-document-contract-audit.md`. Runtime-код не изменялся.


### Сквозная идентификация СИ — целевое направление — 2026-11-28

- Планируется постоянный внутренний идентификатор для каждой карточки СИ, печать наклеек с QR-кодом и/или штрихкодом и применение сканера для быстрого поиска, идентификации и регистрации действий.
- Механизм должен работать сквозным образом на всех этапах: приёмка, поверка, диагностика, ремонт, складские операции, документы и выдача. Это общий механизм Sfera, не только складская функция.
- История меток и их связь с карточкой СИ должны сохраняться при замене наклейки; замена/утрата метки не создаёт новую карточку прибора.
- В коде уже есть ORM `InstrumentLabel` (связь с `Instrument`, типы `QR/BARCODE/DATAMATRIX`, уникальное значение, `is_active`, `replacement_reason`), регистрация в model registry и таблица в начальной migration. Это только persistence; генерация, печать, сканирование и прикладные сценарии не подтверждены.
- Формат внутреннего идентификатора, содержимое кода, правила присвоения/замены, принтеры, сканеры и интеграция по модулям остаются предметом отдельного проектирования. Подробности в `docs/modules/device.md`.


### Восстановление метки СИ при утрате — 2026-11-28

- Наклейка QR/штрихкод — сменный носитель идентификации, а не сама идентичность прибора. Потеря или повреждение метки не должна приводить к созданию новой карточки СИ.
- Для восстановления сотрудник должен найти существующую карточку по доступным реквизитам: заказчик, узел/адрес, заводской или серийный номер, инвентарный номер и другие известные данные; после проверки повторно выпустить и связать метку с той же карточкой.
- Предыдущая метка сохраняется в истории с причиной утраты/замены; новая метка становится действующей. Поиск по реквизитам — резервный путь восстановления, сканирование действующей метки — быстрый путь идентификации.
- Это целевое требование, не описание уже реализованного workflow. Текущая ORM-заготовка InstrumentLabel сама по себе не подтверждает поиск, перевыпуск, повторную привязку или историю операций.
- Уточнён раздел 10.1 docs/modules/device.md. Runtime-код, API, БД, миграции, frontend и production не изменялись.


### Двухэтапная регистрация СИ по метке — 2026-11-28

- Подтверждён обратный порядок: при первом обращении сначала генерируется уникальный код, печатается и наклеивается на прибор; прибор можно вернуть заказчику, а карточку СИ создать позднее с привязкой к уже выпущенному коду.
- До создания карточки метка должна существовать как выпущенная, но ещё не привязанная. После привязки сканирование открывает карточку СИ. Код нельзя повторно использовать для другого прибора.
- Сохраняется и обратный сценарий: поиск существующей карточки по заказчику, узлу/адресу, заводскому/серийному или инвентарному номеру, проверка прибора и выпуск новой метки для прежней карточки. История замен сохраняется.
- Аудит фактической ORM выявил ограничение: InstrumentLabel.instrument_id сейчас nullable=False и имеет FK на instruments.id. Текущая таблица не допускает метку до создания карточки. Это persistence-заготовка, не реализованный workflow; способ поддержки предварительно выпущенной метки требует отдельного проектирования.
- Обновлены docs/modules/device.md и docs/AI_CONTEXT.md. Runtime-код, API, БД, миграции, frontend и production не изменялись.


### Пул меток СИ — повторная печать и аннулирование — 2026-11-28

- Подтверждена модель заранее выпущенных меток: распечатанные, но ещё не привязанные к карточке коды остаются в общем пуле свободных меток и могут быть использованы для любого нового СИ.
- При создании карточки СИ сотрудник сканирует/выбирает свободную метку и привязывает её к карточке. После привязки код навсегда закреплён за этим прибором; повторная привязка к другому СИ запрещена.
- Если требуется повторить печать исправного кода, печатается та же метка с тем же кодом. Это не выпуск нового кода и не изменение состояния; события повторной печати желательно учитывать с датой и сотрудником.
- Если код/наклейка испорчены и не могут использоваться, метка аннулируется с указанием причины. Аннулированный код не возвращается в пул и никогда не используется повторно; вместо него выпускается новый код.
- При замене метки, уже привязанной к СИ, старая запись сохраняется как заменённая, новая связывается с той же карточкой. История не удаляется.
- Целевые состояния: `AVAILABLE` (выпущена, свободна), `BOUND` (привязана к СИ), `REPLACED` (заменена), `VOIDED` (аннулирована). Повторная печать — отдельное действие, а не состояние.
- Постоянная запись создаётся при явном выпуске метки, а не при открытии формы/предварительном просмотре. Формат кода и алгоритм генерации пока не утверждены; код не должен зависеть от ID карточки СИ, а уникальность значения должна обеспечиваться хранилищем.
- Обновлён раздел 10.1 `docs/modules/device.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


### История меток СИ — 2026-11-28

- Уточнено, что для старого/заменённого кода должна быть восстановима полная цепочка идентификации: к какому СИ он относился, когда и кем выпущен, привязан, заменён или аннулирован, с указанием причины и связи с новой меткой при замене.
- Текущее состояние `InstrumentLabel` и история действий должны рассматриваться раздельно: запись метки хранит текущую связь/состояние, а существующий append-only `audit_records` фиксирует выпуск, повторную печать, привязку, замену и аннулирование. Отдельная таблица истории меток пока не требуется.
- Повторная печать исправного кода не создаёт новую метку; испорченный свободный код аннулируется и не возвращается в пул; при замене привязанной метки старая запись сохраняется, новая связывается с тем же СИ.
- История должна позволять ответить на вопросы «откуда появился код», «к какому СИ был привязан», «куда перешёл при замене» и «почему перестал быть действующим».
- Это проектное требование к будущему механизму истории; текущая ORM-заготовка `InstrumentLabel` не подтверждает наличие такого журнала.


### Приёмка партии СИ — маркировка и заполнение позиций заказа — 2026-11-28

- Подтверждён рабочий сценарий для партии приборов: сотрудник принимает фактическое количество СИ, по запросу выпускает и печатает такое же количество уникальных меток, наклеивает их на соответствующие приборы, затем обрабатывает позиции заказа в программе.
- Для каждой позиции сотрудник сканирует метку конкретного прибора и заполняет/создаёт его карточку СИ. Система связывает свободную метку с карточкой, а карточку — с соответствующей позицией заказа.
- Пример: поступили 20 приборов — выпущены и наклеены 20 меток, в заказе обрабатываются 20 позиций, по каждой сканируется метка и заполняется карточка.
- Количество меток определяется фактической партией; обязательная печать фиксированными пакетами/тиражами не требуется. Метки выпускаются по запросу сотрудника.
- Это целевой сценарий, не подтверждение существующей реализации. Обновлены `docs/modules/device.md` и раздел 7 `docs/modules/order.md`. Runtime-код, API, БД, миграции, frontend и production не изменялись.


## Instrument Label checkpoint (2026-11-29)

Instrument label lifecycle and order-intake scanning are implemented on `develop`.

Backend:
- `InstrumentLabel` supports explicit issue, lookup by value, bind, replace and void.
- States: `AVAILABLE`, `BOUND`, `REPLACED`, `VOIDED`.
- Replacement retains the old label-to-instrument link and binds the new label to the same instrument.
- Void is restricted to an unbound available label; replacement and void require a reason.
- Issue/bind/replace/void actions are recorded in append-only audit records.
- Backend local validation: 426 passed, 2 skipped; Ruff check and format check passed.
- Migration `f4c8a2e1b730` was applied locally.

Frontend:
- OrderItem intake supports scanning a label with a keyboard-wedge scanner (code followed by Enter).
- An available label can be bound to an existing or newly created Device; a bound label resolves its existing Device.
- The resolved Device is assigned to the current OrderItem. The existing explicit continue-without-label path remains.
- Bulk OrderItem creation was not changed.
- Local frontend validation: `npm run typecheck` and `npm run build` passed on 2026-11-29.
- Browser input cannot reliably distinguish a hardware scanner from manual keyboard typing; camera scanning is not implemented.

Not yet implemented:
- automatic code generation;
- explicit batch issuance UI and printing/layouts;
- reprint action/audit;
- in-browser camera scanning.

Code format and physical label/printer format remain open design decisions. Codes must be unique, independent of Device IDs, and permanently non-reusable after binding or voiding.

Frontend dependency audit reported 5 high-severity vulnerabilities after `npm ci`. Build/typecheck succeeded, but advisory details have not yet been reviewed. Do not apply `npm audit fix` without inspecting the dependency paths and breaking-change impact.


## Instrument Label Printing Checkpoint (2026-12-19)

Physical label requirements were clarified and recorded in `docs/modules/device.md`:

- label size: 30 × 40 mm;
- primary machine-readable format: QR;
- QR payload is the opaque unique label value only; no customer/device data or internal URL;
- the same value is printed in human-readable form below the QR;
- printed text: ООО «Сфера», customer name, and print date;
- customer name and date are print-instance metadata, not permanent attributes of the reusable AVAILABLE label;
- printer model is not confirmed; Xprinter XP-365B is only a tentative candidate;
- implementation must remain printer-model independent and be verified by a physical test print;
- server PDF versus browser print remains an implementation decision;
- generating a print document must not be represented as proof that the physical label was printed.

Current code findings from GitHub `develop`:

- `InstrumentLabelApplicationService.issue()` accepts an explicit value and issues one label per call.
- `IssueInstrumentLabelCommand` contains only `value` and `label_type`.
- `instrument_labels.value` has a database unique constraint.
- `InstrumentLabelRepository` exposes get/get_by_value/save; no batch/list contract exists.
- Issue, bind, replace and void use Application authorization (`OPERATOR`/ `ADMIN`) and append-only audit records.
- API router state-changing endpoints require authentication and CSRF.
- Existing Application tests cover label lifecycle; no dedicated InstrumentLabel API router test was found in `backend/tests/api`.
- Backend requirements currently do not include a PDF-generation dependency.

Not implemented:
- random code generation;
- atomic batch issuance;
- print document/layout;
- explicit print/reprint audit action;
- dedicated API tests for label routes.

Next implementation design must keep label identity independent of Device IDs, preserve permanent non-reuse, treat customer/date as print-time data, and distinguish issue, print request, and physical print outcome. Code alphabet/length and print rendering location (server PDF or browser) remain open.


## Instrument Label Batch Issuance Checkpoint (2026-12-19)

Implemented and pushed to `develop`:

- Added `POST /instrument-labels/batch`, accepting `count` from 1 to 500.
- Codes are generated with Python's cryptographically secure `secrets.choice`, using the 32-character Crockford Base32 alphabet `0123456789ABCDEFGHJKMNPQRSTVWXYZ`.
- Each code is 16 characters (80 bits of random space), independent of Device IDs and containing no customer/device metadata.
- Every batch is issued atomically in one Unit of Work. Each new label starts as `AVAILABLE`; no Device record is created.
- The database unique constraint remains authoritative. The service checks existing values and retries generation up to 10 times for a candidate collision.
- All `label.issued` audit records for one batch share a single `operation_id`; each record includes the batch size.
- Existing single-label issue endpoint remains unchanged.
- Added Application tests for uniqueness, QR type, AVAILABLE state, shared audit operation and rollback when a unique code cannot be generated.
- Added an API router test confirming authentication and CSRF requirements for batch issuance.
- No database migration or frontend change was required.
- GitHub Actions Backend CI passed for commit `030fbb141d4228a63b1dcf96e4252115b4aafd38`.

Still not implemented:

- issue-batch UI;
- print document/layout for 30 × 40 mm labels;
- customer name and print date as per-print metadata;
- print/reprint request audit;
- confirmation of physical print outcome;
- physical printer validation.

The next runtime stage should inspect the existing frontend patterns and choose a printer-independent rendering approach before implementing the 30 × 40 mm print layout. Do not equate browser/PDF document generation with confirmed physical printing.


## Instrument Label Print Request and Browser Printing Checkpoint (2026-12-19)

Implemented and pushed to `develop`:

Backend:
- Added `POST /instrument-labels/print-request` with `customer_id` and 1–500 unique `label_ids`.
- The Application service validates the customer and every label before writing audit records.
- `AVAILABLE` labels can be printed for any active customer.
- `BOUND` labels can be reprinted only for the customer that owns the linked Device.
- `REPLACED` and `VOIDED` labels are rejected.
- Each label gets a `label.print_requested` append-only audit record; all records in one request share an `operation_id`.
- Audit changes capture the label value, customer ID/name and label state. The label itself is not changed by printing.
- API endpoint requires authentication and CSRF; Application authorization is `OPERATOR`/`ADMIN`.
- No database migration was required.

Frontend:
- Added a label batch issue/print component to the active Customer page.
- The operator enters a quantity (1–500), issues a batch, and the page requests print audit before opening the browser print dialog.
- QR is rendered as SVG using `qrcode.react` 4.2.0 (React 19 peer support, no transitive dependencies).
- Print CSS specifies one physical page per label at 30 × 40 mm.
- Each label shows ООО «Сфера», customer name, QR payload value in text, and print date.
- A repeat-print action is available for the batch while it remains in the current page state; it uses the same label IDs and records another print request. There is not yet a persistent label-pool/list screen to recover a batch after leaving or refreshing the page.
- The browser dialog outcome is not treated as proof that a physical label was printed.

Validation:
- Backend CI passed for the print-request API/service changes through commit `3e61991f6f1031daed5f00cd10180b725c2b63c2`.
- Additional backend test added for preventing a bound label from being printed under another customer's name; CI for the latest backend commit is pending.
- Frontend CI is not configured in the repository. Local validation still required: `npm ci`, `npm run typecheck`, `npm run build`.
- Physical print validation is still required on the working printer/driver; printer model remains unconfirmed.

Next:
- Verify frontend typecheck/build on the working server.
- Perform a physical test print and adjust only if the real output shows scaling, clipping or QR readability issues.
- Consider a persistent available-label pool and reprint search as a separate UI stage.


## Instrument Type Reference Data and Battery Replacement Checkpoint (2026-12-19)

The agreed contract and implementation boundary are recorded in:

```text
docs/checkpoints/2026-12-19-instrument-type-reference-and-battery-replacement.md
```

Current implementation direction:
- InstrumentType is the owner of shared classification and normative reference data.
- Existing InstrumentType records must be editable through the existing backend update use case and frontend UI.
- Add a default-false `battery_replacement_allowed` capability to InstrumentType. It only controls whether the optional «Замена элемента питания» checkbox is shown for an order item; it must not create an operation automatically.
- An explicit operator selection is persisted as `battery_replacement` in the existing `OrderItem.requested_operations` JSON array.
- The Description of Type belongs to InstrumentType, not an individual Device/Instrument or Order.
- Keep an official Rosstandart URL as the primary reference, with number, version/revision and document date metadata.
- Local PDF is an optional independent copy, but its upload, protected storage, replacement and version history are deferred until a proper document/file workflow is designed. Do not add a raw `file_path` to InstrumentType or assume the current Document ORM models provide a working file subsystem.
- Existing InstrumentType records receive `false` for the new capability; no existing order items are changed automatically.


Battery replacement execution boundary:
- `battery_replacement` is registered in the existing requested-operations collection and is selectable only for eligible InstrumentType records.
- There is not yet a persisted execution/completion workflow for this operation.
- Order readiness therefore reports it as not implemented and blocks confirmation while it is requested. Do not remove this blocker or treat the operation as completed until an explicit execution record or completion workflow exists.
