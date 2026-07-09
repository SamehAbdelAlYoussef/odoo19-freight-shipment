{
    'name': 'Freight Shipment Management',
    'version': '19.0.1.0.0',
    'category': 'Operations/Shipping',
    'summary': 'Manage freight shipment requests and their delivery lifecycle',
    'description': """
Freight Shipment Management
===========================
A logistics module to register shipment requests, move each one through a
delivery lifecycle, and print a shipment order PDF for the driver.

Key Features:
- Configurable shipment types (Road, Air, Ocean, Parcel, etc.)
- Shipment requests with auto-generated reference numbers
- Cargo item lines with computed weight/volume totals
- Delivery lifecycle with status tracking (Draft → With Courier → On the Way → Delivered)
- Chatter integration for audit trail
- PDF shipment order report
- Role-based security (Shipment User / Shipment Manager)
    """,
    'author': 'Sameh',
    'website': 'https://github.com/sameh/odoo19-freight-shipment',
    'depends': ['base', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'views/shipment_type_views.xml',
        'views/shipment_request_views.xml',
        'views/menu_views.xml',
        'report/shipment_report.xml',
        'report/shipment_order_template.xml',
    ],
    'demo': [
        'data/demo.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
