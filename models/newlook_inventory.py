from odoo import models, fields, api


class NewLookInventory(models.Model):
    _name = 'newlook.inventory'
    _description = 'NewLook Inventory'
    _order = 'imported_at desc'

    name = fields.Char(string='Title', required=True, readonly=True)
    description = fields.Text(string='Description', readonly=True)
    inventory_id = fields.Integer(string='Inventory ID', required=True, readonly=True)
    total_items = fields.Integer(string='Total Items', readonly=True)
    api_token = fields.Char(string='API Token', required=True)
    imported_at = fields.Datetime(string='Imported At', default=fields.Datetime.now, readonly=True)
    last_synced = fields.Datetime(string='Last Synced', readonly=True)

    field_ids = fields.One2many(
        'newlook.field',
        'inventory_id',
        string='Fields',
        readonly=True
    )

    field_count = fields.Integer(string='Field Count', compute='_compute_field_count', store=True)

    _sql_constraints = [
        ('inventory_id_unique', 'UNIQUE(inventory_id)', 'This inventory has already been imported!')
    ]

    @api.depends('field_ids')
    def _compute_field_count(self):
        for record in self:
            record.field_count = len(record.field_ids)

    def action_refresh_data(self):
        self.ensure_one()
        wizard = self.env['newlook.import.wizard'].create({
            'api_token': self.api_token,
            'mode': 'update',
            'inventory_to_update': self.id
        })
        return wizard.action_import()
