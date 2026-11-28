# Document module contract audit — 2026-11-28

**Branch:** `develop`  
**Inspected commit:** `b936592ae4775e9554d6b2db16688f6aa88fe5e3`  
**Status:** `BASIC_PERSISTENCE_ONLY` — ORM models and tables exist; no working document application, API, file-storage workflow, or frontend feature was found.

## 1. Scope

Audited the current Document/DocumentTemplate implementation against the newly confirmed business needs:

- acceptance act for instruments received from a customer;
- accounting documents, including UPD, accompanying order issue;
- paper verification certificate issued when requested by the customer;
- additional agreement documenting changes/additions to an already agreed order.

This is a GitHub source audit. No local runtime, database, or production checks were performed.

## 2. Confirmed implementation

### 2.1 ORM and persistence

Sources:

- `backend/app/models/document.py`
- `backend/app/models/document_template.py`
- `backend/app/models/base_model.py`
- `backend/app/db/model_registry.py`
- `backend/alembic/versions/b57f770d88ad_create_initial_sfera_models.py`

`Document` currently contains inherited `id`, timestamps and `archived`, plus:

- optional `order_id`;
- optional `document_template_id`;
- required `name`;
- optional `file_path`;
- optional `comment`.

`DocumentTemplate` currently contains inherited `id`, timestamps and `archived`, plus:

- `name`;
- `document_type` as an unconstrained string;
- `version` as a string label;
- optional `template_path`;
- optional `description`.

Both models are imported by `backend/app/db/model_registry.py`. The initial migration creates `document_templates` and `documents`. This confirms database persistence only.

The `Document` model has no direct links to `OrderItem`, `Instrument`, or `Verification`. It has no document number, issue/registration status, issuer, recipient, signature data, binary metadata, hash, or instance-version relation. The template's version string does not version issued document instances.

### 2.2 Application, API, frontend and storage

At the inspected commit, the repository tree contains:

- no Document domain package;
- no Document application service/use cases;
- no Document repository implementation;
- no Document API router or schemas;
- no Document frontend feature/page;
- no dedicated file upload/download/storage adapter;
- no document-specific tests.

`backend/app/main.py` does not register a Document router. The existing `file_path` string does not establish how binary content is stored, protected, backed up, downloaded, or retained.

### 2.3 Verification source data

The current `Verification` ORM model is linked to `OrderItem` and stores verification status, result, decision date, validity date, methodology and type. It does not currently store a certificate file or certificate number. A certificate workflow therefore cannot be inferred from the current Verification model.

The `Instrument` model has no document/passport relationship. An order-level `Document.order_id` is insufficient to identify the exact Verification to which a certificate belongs when an order contains multiple instruments.

## 3. Mapping confirmed business needs to current implementation

| Business document | Current support | Finding |
|---|---|---|
| Instrument acceptance act | Basic Document row may reference an Order | No creation/printing/signing workflow; no item-level acceptance association or confirmed template |
| UPD and related accounting documents | Basic Document row may reference an Order | No accounting integration, generation, registration, issue tracking or transfer workflow |
| Paper verification certificate on customer request | Basic Document row may reference an Order | No direct Verification relation, certificate source, template, generation or print workflow |
| Additional agreement to an order | Basic Document row may reference an Order | Can conceptually be stored as an order attachment; no separate agreement entity/workflow is required at this stage |

The table describes current capability only; it does not prescribe that all documents must be generated inside Sfera. In particular, accounting calculations and payment confirmation remain the responsibility of accounting.

### UPD: two supported document-origin scenarios

Both workflows are valid and must be supported by the future Document contract:

1. Accounting prepares the UPD in its own system; an employee attaches the ready document to the order in Sfera.
2. Sfera prepares the required data for accounting; accounting forms the UPD in its own system and returns the resulting document to Sfera.

In both scenarios Sfera records the UPD against the order and tracks its formation/receipt and transfer to the customer. This tracking is the common outcome of both workflows, not a third mutually exclusive generation mode. Sfera does not replace accounting calculations or accounting confirmation of payment.

The document-origin flow must therefore not be hard-coded to a single direction of exchange.

## 4. Boundaries

- Do not describe the existing ORM models as a functioning document module.
- Do not assume `file_path` is a secure or operational file-storage solution.
- Do not treat `DocumentTemplate.version` as issued-document version history.
- Do not treat a Verification result/card printout as a legally valid paper certificate without checking the applicable requirements and authoritative source.
- The acceptance act must preserve the actual accepted-instrument list as evidence of custody transfer. The certificate must be associated with the specific Verification execution/result, not only the Order, if the business workflow is implemented.
- Keep acceptance act, UPD, verification certificate and additional agreement as distinct document purposes and events.
- At this stage, an additional agreement is stored as a document linked to the order with its changes recorded; no separate domain entity or workflow is introduced.
- Keep accounting calculations and payment confirmation outside the Document module's assumed responsibility.

## 5. Next design decisions

Before implementation, clarify the smallest real workflow for each document:

1. Acceptance act: the target workflow is controlled within the order. The employee receives instruments, records the actually accepted instruments in the order, generates and prints the act from the order, and hands it to the customer. Acceptance is considered complete after the act is prepared and handed over. A customer-prepared list is not a prerequisite. The act must reflect only instruments actually received and recorded, not the planned order contents, and is certified by signatures of the transfer participants. Exact form, requisites and signing arrangement remain to be designed. Until in-system generation/printing is implemented, the system must allow retention of an externally prepared signed act.
2. UPD: two document-origin scenarios are confirmed: attach a ready UPD from the accounting system, or prepare data in Sfera and receive the UPD formed by accounting. In both cases Sfera records the document against the order and tracks formation/receipt and transfer to the customer. Exact exchange format and the full set of tracked facts remain to be defined.
3. Verification certificate: authoritative source of certificate data/file, exact required content/form, who prints/issues it, how customer request is recorded, and how the issued copy is associated with a specific Verification.
4. Additional agreement: which file formats are accepted and what minimum change summary must be retained alongside the file.

No runtime code, API, database schema, migrations, frontend, or production deployment was changed by this audit.
