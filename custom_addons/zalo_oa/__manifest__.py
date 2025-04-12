{
    'name': "Zalo Integration",
    'version': '1.0',
    'summary': 'Integrate Zalo OA with Odoo 17',
    'depends': ['base', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'views/zalo_menu.xml',
        'views/zalo_message_views.xml',
        'views/res_partner_views.xml',
        'views/zalo_config_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}