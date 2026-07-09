from odoo import _, api, fields, models
from odoo.exceptions import UserError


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
    user_id = fields.Many2one(
        'res.users',
        string='Responsible',
        default=lambda self: self.env.user,
        tracking=True,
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

    # -------------------------------------------------------
    # Lifecycle actions
    # -------------------------------------------------------

    def action_confirm_courier(self):
        """Move from draft → with_courier. Requires at least one cargo line."""
        for shipment in self:
            if shipment.state != 'draft':
                raise UserError(_(
                    'Only shipments in "Preparing" status can be confirmed '
                    'with a courier.'
                ))
            if not shipment.cargo_item_ids:
                raise UserError(_(
                    'You cannot send a shipment with a courier while it has '
                    'no cargo items. Please add at least one cargo line before '
                    'confirming the courier.'
                ))
            shipment.state = 'with_courier'
            shipment.message_post(body=_(
                'Shipment confirmed with courier.'
            ))

    def action_start_transit(self):
        """Move from with_courier → on_the_way."""
        for shipment in self:
            if shipment.state != 'with_courier':
                raise UserError(_(
                    'Only shipments in "With Courier" status can start transit.'
                ))
            shipment.state = 'on_the_way'
            shipment.message_post(body=_(
                'Shipment is now in transit.'
            ))

    def action_mark_delivered(self):
        """Move from on_the_way → delivered."""
        for shipment in self:
            if shipment.state != 'on_the_way':
                raise UserError(_(
                    'Only shipments in "On the Way" status can be marked '
                    'as delivered.'
                ))
            shipment.state = 'delivered'
            shipment.message_post(body=_(
                'Shipment has been delivered.'
            ))

    def action_reset_to_draft(self):
        """Reset a cancelled or delivered shipment back to draft."""
        for shipment in self:
            if shipment.state not in ('cancelled', 'delivered'):
                raise UserError(_(
                    'Only cancelled or delivered shipments can be reset to draft.'
                ))
            shipment.state = 'draft'
            shipment.message_post(body=_(
                'Shipment reset to draft.'
            ))

    def action_cancel(self):
        """Cancel a shipment that hasn't been delivered yet."""
        for shipment in self:
            if shipment.state == 'delivered':
                raise UserError(_(
                    'A delivered shipment cannot be cancelled.'
                ))
            shipment.state = 'cancelled'
            shipment.message_post(body=_(
                'Shipment has been cancelled.'
            ))
