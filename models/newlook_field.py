from odoo import models, fields


class NewLookField(models.Model):
    _name = 'newlook.field'
    _description = 'NewLook Inventory Field'
    _order = 'sequence, id'

    name = fields.Char(string='Field Title', required=True, readonly=True)
    field_type = fields.Selection([
        ('string', 'String'),
        ('text', 'Text'),
        ('number', 'Number'),
        ('link', 'Link'),
        ('boolean', 'Boolean'),
    ], string='Field Type', required=True, readonly=True)

    inventory_id = fields.Many2one('newlook.inventory', string='Inventory', required=True, ondelete='cascade', readonly=True)

    sequence = fields.Integer(string='Sequence', default=10, readonly=True)

    number_average = fields.Float(string='Average', readonly=True)
    number_min = fields.Float(string='Minimum', readonly=True)
    number_max = fields.Float(string='Maximum', readonly=True)
    number_count = fields.Integer(string='Count', readonly=True)

    text_popular_values = fields.Text(string='Popular Values', readonly=True, help='Top 10 most popular values')
    text_unique_count = fields.Integer(string='Unique Values', readonly=True)

    def name_get(self):
        result = []
        for record in self:
            name = f"{record.name} ({record.field_type})"
            result.append((record.id, name))
        return result
