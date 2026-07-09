from odoo import fields, models


class ShipmentType(models.Model):
    _name = 'shipment.type'
    _description = 'Shipment Type'
    _order = 'name'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    category = fields.Selection(
        selection=[
            ('road', 'Road'),
            ('air', 'Air'),
            ('ocean', 'Ocean'),
            ('parcel', 'Parcel'),
            ('other', 'Other'),
        ],
        required=True,
        default='road',
    )
    active = fields.Boolean(default=True)
