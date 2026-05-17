{
    "name": "GitHub API Integration",
    "version": "18.0.1.0.0",
    "author": "Vishal Sharma",
    "category": "Tools",
    "summary": "Fetch GitHub repositories by username into Odoo",
    "depends": ['base'],
    "data": [
        'security/ir.model.access.csv',
        'views/github_api_views.xml',
    ],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
