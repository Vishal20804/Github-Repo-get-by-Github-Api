from odoo import models, fields, api
from odoo.exceptions import UserError


class GithubFetchWizard(models.TransientModel):

    _name = 'github.fetch.wizard'
    _description = 'GitHub Fetch Repos Wizard'

    username = fields.Char(
        string='GitHub Username',
        required=True,
        help='e.g. torvalds, microsoft, google'
    )

    status_message = fields.Char(
        string='Status',
        readonly=True,
        default='Enter a GitHub username and click Fetch Repos'
    )

    def action_fetch_repos(self):

        if not self.username or not self.username.strip():
            raise UserError("Username required to fetch repositories.")

        service = self.env['github.repo.fetch']
        count = service.fetch_github_repos(self.username.strip())

        return {
            'type': 'ir.actions.act_window',
            'name': f'GitHub Repos — {self.username}',
            'res_model': 'github.repo',
            'view_mode': 'list,form',
            'domain': [('owner_name', '=', self.username.strip())],
            'target': 'current',      
            'context': {
                'search_default_owner': self.username,
            },
        }
