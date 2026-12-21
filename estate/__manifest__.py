{
    'name': 'Real Estate',
    'author': 'Raul Oliva García',
    'license': 'LGPL-3',
    'category': 'Real Estate/Brokerage',
    'depends': ['base', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.access.csv',
        'data/estate.property.type.csv',
        'views/estate_property_views.xml',
        'views/estate_property_offer_views.xml',
        'views/estate_property_type_views.xml',
        'views/estate_property_tag_views.xml',
        'views/res_users_views.xml',
        'views/estate_menus.xml',
        'report/estate_property_reports.xml',
        'report/estate_property_templates.xml'
    ],
    'demo': [
        'demo/estate_property_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'estate/static/src/**/*',
        ],
    },
    'application': True,
}
