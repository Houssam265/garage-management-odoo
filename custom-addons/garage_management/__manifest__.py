{
    'name': 'Garage Management',
    'version': '1.0',
    'category': 'Services/Field Service',
    'summary': 'Gestion des réparations auto/moto',
    'description': """
        Module de gestion d'un atelier de réparation automobile et moto.
        Suivi des véhicules, réparations, mécaniciens et pièces utilisées.
    """,
    'author': 'Houssam',
    'depends': ['base', 'sale', 'stock', 'mail', 'web'],
    'data': [
        'security/garage_security.xml',
        'security/ir.model.access.csv',
        'data/mail_template_data.xml',
        'views/garage_vehicule_views.xml',
        'views/garage_reparation_views.xml',
        'views/garage_menus.xml',
        'reports/garage_reparation_report.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}