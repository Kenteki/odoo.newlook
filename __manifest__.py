{
    'name': 'NewLook Inventory Viewer',
    'version': '1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'inventory aggregations from NewLook',
    'description': '''
        NewLook Inventory Viewer
    ''',
    'author': 'NewLook',
    'website': 'https://newlook.com',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/newlook_inventory_views.xml',
        'views/newlook_field_views.xml',
        'views/import_inventory_wizard_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
