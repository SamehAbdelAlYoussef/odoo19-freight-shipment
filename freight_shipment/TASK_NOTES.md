# TASK NOTES — Freight Shipment Management Module

## Context

Built a complete Odoo 19 module for a logistics team to register shipment requests,
track them through a delivery lifecycle, and print shipment order PDFs for drivers.

**Assumptions made:**
- Single-company deployment (no multi-company rules needed).
- Users within the same security group share all records — no per-user data
  isolation. This is appropriate for a logistics team where visibility across
  shipments is expected. If multi-user data separation were needed, record rules
  in `security/shipment_security.xml` would be the right approach.
- The module uses `mail.thread` for audit trail (chatter) — this means the
  `mail` module must be installed, which is a safe assumption in Odoo 19.
- Shipment reference numbers use `ir.sequence` with the prefix `SHP/%(year)s/`
  and 5-digit zero-padding (e.g., `SHP/2026/00001`).

## What You Did

### Outcomes delivered

1. **Shipment Types** — A configuration model (`shipment.type`) with name, code,
   category (Road/Air/Ocean/Parcel/Other), and active (archive) fields. Managers
   maintain these; Users read them.

2. **Shipment Requests** — Core model (`shipment.request`) with:
   - Auto-generated reference via `ir.sequence` (`SHP/%(year)s/00001`)
   - Customer (`res.partner`), shipment type (many2one), origin, destination
   - Requested pickup/delivery dates
   - Cargo item lines (one2many) with description, quantity, weight, volume
   - Computed total weight and total volume (stored, recomputed on cargo changes)

3. **Delivery Lifecycle** — State selection field with 5 values:
   `draft → with_courier → on_the_way → delivered` (+ `cancelled`).
   Transitions driven ONLY by button methods, never by manual editing. Statusbar
   widget with `statusbar_visible` controls visibility. Validation blocks
   `draft → with_courier` when there are zero cargo lines.

4. **Audit Trail** — Inherits `mail.thread` and `mail.activity.mixin`. State
   field has `tracking=True`. Explicit `message_post` on each state transition.

5. **Security** — Two groups: Shipment User (CRUD on requests/cargo, read-only
   on types) and Shipment Manager (full access including type management).
   Implemented via `security.xml` groups and `ir.model.access.csv`. Group-level
   access is sufficient because all users in the logistics team share visibility.

6. **Views** — List view with color-coded rows, kanban view grouped by state
   (all stages visible), form view with statusbar header buttons + chatter,
   search view with status/type/customer filters and group-by options.

7. **PDF Report** — QWeb report ("Shipment Order") showing reference, customer,
   origin/destination, cargo line items table, total weight, total volume, and
   current status. Uses standard `web.external_layout`.

8. **Menu Structure** — Top-level "Freight" menu with "Shipment Requests" and
   "Configuration → Shipment Types" sub-menus.

9. **Arabic Translation** — Full `ar.po` translation file at `i18n/ar.po` with
   89 strings translated to Arabic covering all models, fields, selection values,
   buttons, filters, error messages, chatter posts, report labels, and help text.

### Out of scope (Future Ideas)

- **Pricing / Rating**: Cost calculation per shipment based on weight, distance,
  or carrier rates. Could add `currency_id`, `estimated_cost`, `actual_cost`
  fields.
- **Carrier/API Integration**: Real-time tracking numbers, carrier label
  generation, or API integration with shipping providers (DHL, FedEx, etc.).
- **Project / Fleet / Accounting**: Linking shipments to projects, assigning
  specific fleet vehicles/drivers, generating invoices from shipments.
- **Customer Portal**: Let customers view their shipment status via the portal.
- **Multi-company**: `company_id` field with record rules for multi-company
  deployments.

## Findings, Caveats, and Setup

### Caveats

- **Kanban grouping by selection field**: The kanban view uses
  `default_group_by="state"` on a plain selection field (not a `stage_id`
  many2one). Odoo 19 handles this correctly — each selection value renders as a
  kanban column. Empty groups show with zero cards inside them, which is the
  desired behavior (all stages visible even when empty). No `group_create`
  concern because selection fields cannot have user-created values.

- **`<list>` vs `<tree>`**: Odoo 19 has moved to `<list>` as the canonical tag
  for list/table views. The deprecated `<tree>` tag still works but `<list>` is
  used throughout this module for forward compatibility.

- **No `attrs`/`states` in XML**: Following Odoo 17+ conventions, all
  conditional visibility uses inline expressions like
  `invisible="state != 'draft'"` instead of the legacy `attrs`/`states`
  attributes.

### Odoo 19 compatibility issues encountered and resolved

1. **`res.groups` no longer has `category_id`**: In Odoo 19, groups use an
   intermediate `privilege_id` field (→ `res.groups.privilege` → `category_id`
   → `ir.module.category`). Fixed by creating a `res.groups.privilege` record
   and referencing it via `privilege_id` instead of the old `category_id`.

2. **Search views: `<group expand="0">` removed**: Odoo 19 search views no
   longer support wrapping group-by filters in `<group expand="0">`. Filters
   must be placed directly inside `<search>` with `<separator/>` tags between
   filter groups.

3. **Kanban template name changed**: Odoo 19 uses `<t t-name="card">` for
   kanban card templates (not `kanban-box` or `kanban-card` from older
   versions). Also requires Bootstrap 5 classes (`row`, `col-*`) instead of
   legacy `oe_kanban_*` CSS classes.

4. **Kanban `<i>` tag requires `title`**: Odoo 19 enforces accessibility — any
   `<i>` tag with Font Awesome classes must have a `title` attribute.

5. **PDF report: `t-field` not allowed on `<td>`**: QWeb `t-field` directives
   cannot be placed directly on `<td>` elements. Must wrap in a child
   `<span t-field="..."/>`.

6. **PDF report: single `web.external_layout` per report**: For multi-record
   prints with unpatched QT, `web.external_layout` must be called ONCE with the
   `t-foreach` loop INSIDE it (not wrapping it). This produces a single
   `<div class="article">` → single body → avoids wkhtmltopdf "multiple
   documents" error. Page breaks between records use
   `<p style="page-break-after: always;"/>`. The `o` variable for layout
   metadata is pre-set via `t-set="o" t-value="docs[:1]"`.

7. **PDF report: `web.html_container` required**: Wrapping the template in
   `web.html_container` (which calls `web.report_layout`) is necessary to
   provide the `<main>` element that `_prepare_html` expects when extracting
   report bodies, headers, and footers.

8. **`print_report_name` format**: Odoo 19 uses Python expression format
   `'Shipment Order - %s' % (object.reference)` rather than the old
   `(object.reference or 'Shipment') + ' - Shipment Order'` pattern.

- **Push authentication**: GitHub push failed during development due to missing
  credentials in this environment. All commits are local and can be pushed after
  configuring a personal access token or SSH key.

### Setup — How to install and try the module

1. **Prerequisites**: A running Odoo 19 instance (local, Docker, or server).
   The `mail` module must be installed (it's a dependency).

2. **Add module path**: Copy or symlink the `freight_shipment/` folder into your
   Odoo addons path. For example:
   ```bash
   ln -s /path/to/odoo19-freight-shipment/freight_shipment \
         /path/to/odoo/custom-addons/freight_shipment
   ```

3. **Update apps list**: In Odoo, go to Apps → Update Apps List (Debug mode
   required), or restart Odoo with `--update all`.

4. **Install**: Search for "Freight Shipment" in Apps and click Install.

5. **Test workflow**:
   - Go to Freight → Configuration → Shipment Types. Create types (Road, Air, etc.).
   - Go to Freight → Shipment Requests. Create a new request with a customer,
     type, origin, destination, and at least one cargo line.
   - Use the statusbar buttons to progress: Confirm Courier → Start Transit →
     Mark Delivered.
   - Try confirming a courier with zero cargo lines — observe the UserError.
   - Click Print → Shipment Order to generate the PDF.

6. **Testing the module (if you can't run Odoo)**: All Python files follow Odoo
   19 API conventions. You can verify syntax with `python -m py_compile` on each
   `.py` file. XML files follow Odoo schema — validate by installing in a test
   database and checking the Odoo log for errors during module installation.

## Data Model and Why

### Models and Relationships

```
shipment.type (configuration)
    │
    │ many2one (shipment_type_id)
    ▼
shipment.request ─────────────── shipment.cargo.item
    │                                   │
    │ one2many (cargo_item_ids)         │ many2one (shipment_request_id)
    └───────────────────────────────────┘
```

### `shipment.type`
Stores the configurable list of shipment categories. Separated from
`shipment.request` because:
- Types are maintained by Managers independently of any specific shipment.
- Types may be archived (`active=False`) without affecting historical shipments.
- This follows Odoo's "configuration model" pattern — clean separation of
  master data from transactional data.

### `shipment.request`
The central transactional model. Key design decisions:
- **`reference` via `ir.sequence`**: Guarantees uniqueness, supports yearly
  reset, and is a standard Odoo pattern rather than `name_get` overrides or
  manual numbering.
- **State as a selection field** (not a `stage_id` many2one): The lifecycle is
  fixed by business rules (4 linear stages + cancel). A full `stage` model would
  be overkill — there's no need for users to create custom stages. A selection
  field is simpler, faster, and avoids an extra model.
- **Computed totals with `store=True`**: Total weight/volume are computed from
  cargo lines. Storing them enables:
  - Searching/filtering shipments by weight or volume range
  - Grouping in reports without recomputation
  - Better performance on list views with many records
  Using `@api.depends('cargo_item_ids.weight', 'cargo_item_ids.volume')` ensures
  Odoo's ORM invalidates the cache correctly when cargo lines change.
- **`mail.thread` inheritance**: Provides built-in chatter, follower management,
  and activity scheduling without custom code.

### `shipment.cargo.item`
A line-item model linked via `many2one` to `shipment.request`. Why a separate
model (not JSON or serialized fields):
- Each cargo item is a first-class record that can be reported on independently.
- The ORM can compute aggregates (`total_weight`, `total_volume`) efficiently.
- Users can add/remove/edit lines through standard Odoo one2many widgets.
- `ondelete='cascade'` ensures cargo items are cleaned up when their parent
  shipment is deleted.

### Why not a single table?
Splitting into three models (`shipment.type`, `shipment.request`,
`shipment.cargo.item`) follows Odoo's relational design philosophy:
- **shipment.type**: Reference/configuration data, shared across all shipments.
- **shipment.request**: Header-level transaction data (who, where, when, status).
- **shipment.cargo.item**: Line-level detail (what, how much, how heavy).

This avoids data duplication (a type name change updates all linked shipments),
enables independent access control (Managers manage types, Users create
shipments), and follows the standard Odoo header/line pattern used throughout
the framework (sale.order/sale.order.line, purchase.order/purchase.order.line,
etc.).


### If the business later needs a configurable delivery pipeline (custom stages per shipment type), the state field could be replaced with a shipment.stage model similar to crm.stage. This was intentionally avoided here since the current lifecycle is a fixed 4-step business process, and a selection field is simpler and safer.
