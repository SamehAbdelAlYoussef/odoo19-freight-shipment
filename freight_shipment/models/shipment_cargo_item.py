from odoo import fields, models


class ShipmentCargoItem(models.Model):
    _name = 'shipment.cargo.item'
    _description = 'Shipment Cargo Item'
    _order = 'id'

    shipment_request_id = fields.Many2one(
        'shipment.request',
        string='Shipment Request',
        required=True,
        ondelete='cascade',
    )
    description = fields.Char(required=True)
    quantity = fields.Float(required=True, default=1.0)
    weight = fields.Float(string='Weight (kg)', required=True, default=0.0)
    volume = fields.Float(string='Volume (m³)', required=True, default=0.0)
