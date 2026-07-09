# Odoo 19 — Freight Shipment Management

A complete Odoo 19 module for logistics teams to register shipment requests,
track them through a delivery lifecycle, and print shipment order PDFs for
drivers.

## Features

- **Configurable Shipment Types** — Road, Air, Ocean, Parcel, and custom categories
- **Shipment Requests** — Auto-generated reference numbers, customer assignment,
  origin/destination, pickup and delivery dates
- **Cargo Management** — Multi-line cargo items with weight and volume tracking,
  automatic totals
- **Delivery Lifecycle** — Draft → With Courier → On the Way → Delivered, with
  validation and audit trail
- **Chatter Integration** — Full activity tracking and status change history
- **PDF Report** — Professional shipment order document for drivers
- **Role-based Security** — Shipment User and Shipment Manager groups

## Installation

1. Copy the `freight_shipment/` folder to your Odoo addons path
2. Update the apps list (Apps → Update Apps List)
3. Search for "Freight Shipment" and click Install

Requires Odoo 19 with the `mail` module installed.

## Usage

1. **Configure Types**: Freight → Configuration → Shipment Types (Manager only)
2. **Create Shipments**: Freight → Shipment Requests → New
3. **Add Cargo**: Fill in cargo items on the shipment form
4. **Process**: Use statusbar buttons to advance through the delivery lifecycle
5. **Print**: Use the Print action to generate a Shipment Order PDF

## Documentation

See [TASK_NOTES.md](freight_shipment/TASK_NOTES.md) for detailed architecture
decisions, data model rationale, and development notes.

## License

LGPL-3
