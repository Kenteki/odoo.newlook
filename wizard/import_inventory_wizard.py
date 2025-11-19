import requests
import json
from odoo import models, fields, api
from odoo.exceptions import UserError


class ImportInventoryWizard(models.TransientModel):
    _name = 'newlook.import.wizard'
    _description = 'Import Inventory from NewLook'

    api_token = fields.Char(string='API Token', required=True, help='Enter the API token from NewLook')
    api_url = fields.Char(
        string='API URL',
        default='http://localhost:5070/api/inventory/data',
        required=True,
        help='NewLook API endpoint'
    )
    mode = fields.Selection([
        ('new', 'Import New'),
        ('update', 'Update Existing')
    ], string='Mode', default='new')
    inventory_to_update = fields.Many2one('newlook.inventory', string='Inventory to Update')

    def action_import(self):
        self.ensure_one()

        try:
            headers = {
                'X-API-Token': self.api_token,
                'Content-Type': 'application/json'
            }

            response = requests.get(self.api_url, headers=headers, timeout=30)

            if response.status_code == 401:
                raise UserError('Invalid or expired API token. Please check your token and try again.')
            elif response.status_code != 200:
                raise UserError(f'API request failed with status {response.status_code}: {response.text}')

            data = response.json()

            if self.mode == 'update' and self.inventory_to_update:
                inventory = self.inventory_to_update
                inventory.write({
                    'name': data.get('title'),
                    'description': data.get('description'),
                    'total_items': data.get('totalItems', 0),
                    'last_synced': fields.Datetime.now(),
                })
                inventory.field_ids.unlink()
            else:
                existing = self.env['newlook.inventory'].search([
                    ('inventory_id', '=', data.get('inventoryId'))
                ], limit=1)

                if existing:
                    raise UserError(f'Inventory "{data.get("title")}" has already been imported. '
                                    f'Please use the refresh action to update it.')

                inventory = self.env['newlook.inventory'].create({
                    'name': data.get('title'),
                    'description': data.get('description'),
                    'inventory_id': data.get('inventoryId'),
                    'total_items': data.get('totalItems', 0),
                    'api_token': self.api_token,
                    'last_synced': fields.Datetime.now(),
                })

            field_vals = []
            for idx, field_data in enumerate(data.get('fields', []), 1):
                field_val = {
                    'name': field_data.get('fieldTitle'),
                    'field_type': field_data.get('fieldType'),
                    'inventory_id': inventory.id,
                    'sequence': idx * 10,
                }

                if field_data.get('numberData'):
                    num_data = field_data['numberData']
                    field_val.update({
                        'number_average': num_data.get('average'),
                        'number_min': num_data.get('min'),
                        'number_max': num_data.get('max'),
                        'number_count': num_data.get('count', 0),
                    })

                if field_data.get('textData'):
                    text_data = field_data['textData']
                    popular_values = text_data.get('mostPopularValues', [])
                    popular_str = '\n'.join([
                        f"{v.get('value')}: {v.get('count')} occurrences"
                        for v in popular_values
                    ])
                    field_val.update({
                        'text_popular_values': popular_str,
                        'text_unique_count': text_data.get('totalUniqueValues', 0),
                    })

                field_vals.append(field_val)

            if field_vals:
                self.env['newlook.field'].create(field_vals)

            return {
                'type': 'ir.actions.act_window',
                'name': 'Inventory Details',
                'res_model': 'newlook.inventory',
                'res_id': inventory.id,
                'view_mode': 'form',
                'target': 'current',
            }

        except requests.exceptions.RequestException as e:
            raise UserError(f'Network error: {str(e)}. Please check the API URL and try again.')
        except json.JSONDecodeError:
            raise UserError('Invalid response from API. Please check the API URL.')
        except Exception as e:
            raise UserError(f'Import failed: {str(e)}')
