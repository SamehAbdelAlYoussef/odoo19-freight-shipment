from odoo import api, fields, models


class ShipmentRequest(models.Model):
    _name = 'shipment.request'
    _description = 'Shipment Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'reference'

    reference = fields.Char(
        string='Reference',
        readonly=True,
        copy=False,
        default='New',
    )
    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True,
    )
    shipment_type_id = fields.Many2one(
        'shipment.type',
        string='Shipment Type',
        required=True,
        tracking=True,
    )
    origin = fields.Char(
        required=True,
        tracking=True,
    )
    destination = fields.Char(
        required=True,
        tracking=True,
    )
    requested_pickup_date = fields.Date(
        string='Requested Pickup Date',
        tracking=True,
    )
    requested_delivery_date = fields.Date(
        string='Requested Delivery Date',
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Preparing'),
            ('with_courier', 'With Courier'),
            ('on_the_way', 'On the Way'),
            ('delivered', 'Delivered'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )
    cargo_item_ids = fields.One2many(
        'shipment.cargo.item',
        'shipment_request_id',
        string='Cargo Items',
        copy=True,
    )
    total_weight = fields.Float(
        string='Total Weight (kg)',
        compute='_compute_totals',
        store=True,
    )
    total_volume = fields.Float(
        string='Total Volume (m³)',
        compute='_compute_totals',
        store=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'New') == 'New':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'shipment.request'
                ) or 'New'
        return super().create(vals_list)

    @api.depends('cargo_item_ids.weight', 'cargo_item_ids.volume')
    def _compute_totals(self):
        for shipment in self:
            shipment.total_weight = sum(
                shipment.cargo_item_ids.mapped('weight')
            )
            shipment.total_volume = sum(
                shipment.cargo_item_ids.mapped('volume')
            )
