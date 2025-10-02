{
    'name': 'Sales Project Extension',
    'version': '1.0',
    'summary': 'Advanced integration between Sales and Project modules.',
    'author': 'Your Company Name',
    'category': 'Sales/Sales',
    'depends': [
        'sale_management',
        'project',
        'sale_project',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_view.xml',
        'views/project_task_view.xml',
        
    ],
    'installable': True,
    'application': False,
}