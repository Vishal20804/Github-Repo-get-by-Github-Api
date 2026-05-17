from odoo import models, fields, api, _
import requests
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)

class GithubModelFetchRepo(models.AbstractModel):
    _name = 'github.repo.fetch'
    _description = 'Github Repo Fetch Service'

    @api.model
    def _get_api_token(self):
        ICP = self.env['ir.config_parameter'].sudo()
        return ICP.get_param('github.api_token', False)

    @api.model
    def fetch_github_repos(self, username):
        if not username or not username.strip():
            raise UserError("Username required to fetch repositories.")

        username = username.strip()

        url = f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"

        headers = {
            'Accept': 'application/vnd.github+json',
            'X-GitHub-Api-Version': '2022-11-28',
        }

        token = self._get_api_token()
        if token:
            headers['Authorization'] = f'Bearer {token}'

        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            repos_data = response.json()
            _logger.info(f"Fetched {len(repos_data)} repos for user '{username}' from GitHub. {repos_data}")
        except requests.exceptions.ConnectionError:
            raise UserError("Internet connection Issue.")
        except requests.exceptions.Timeout:
            raise UserError("GitHub response Issue.")
        except requests.exceptions.HTTPError as e:
            if response.status_code == 404:
                raise UserError(f"GitHub  '{username}' Not found.")
            if response.status_code == 403:
                raise UserError("GitHub rate limit exceed.")
            raise UserError(f"GitHub API error: {str(e)}")

        self.env['github.repo'].sudo().search([
            ('owner_name', '=', username)
        ]).unlink()

        GithubRepo = self.env['github.repo'].sudo()
        saved = 0

        for repo in repos_data:
            GithubRepo.create({
                'name':             repo.get('name', ''),
                'owner_name':       repo.get('owner', {}).get('login', username),
                'description':      repo.get('description') or '',
                'html_url':         repo.get('html_url', ''),
                'stargazers_count': repo.get('stargazers_count', 0),
                'forks_count':      repo.get('forks_count', 0),
                'language':         repo.get('language') or 'Not specified',
                'is_private':       repo.get('private', False),
                'open_issues':      repo.get('open_issues_count', 0),
                'watchers_count':   repo.get('watchers_count', 0),
                'repo_created_at':  repo.get('created_at', ''),
            })
            saved += 1

        return saved


class GithubRepo(models.Model):
    _name = 'github.repo'
    _description = 'GitHub Repository'
    _order = 'stargazers_count desc'

    name             = fields.Char(string='Repository Name', readonly=True)
    owner_name       = fields.Char(string='GitHub Username', readonly=True)
    description      = fields.Text(string='Description', readonly=True)
    html_url         = fields.Char(string='Repository URL', readonly=True)
    language         = fields.Char(string='Language', readonly=True)
    stargazers_count = fields.Integer(string='Stars', readonly=True)
    forks_count      = fields.Integer(string='Forks', readonly=True)
    open_issues      = fields.Integer(string='Open Issues', readonly=True)
    watchers_count   = fields.Integer(string='Watchers', readonly=True)
    is_private       = fields.Boolean(string='Private Repo', readonly=True)
    repo_created_at  = fields.Char(string='Created At', readonly=True)
