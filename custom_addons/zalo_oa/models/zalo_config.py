from odoo import models, fields, api
import requests
from urllib.parse import urlencode
import logging

_logger = logging.getLogger(__name__)

class ZaloConfig(models.Model):
    _name = 'zalo.config'
    _description = 'Zalo OA Configuration'

    name = fields.Char(string='Name', default='Zalo OA Config')
    app_id = fields.Char(string='App ID')
    secret_key = fields.Char(string='Secret Key')
    access_token = fields.Char(string='Access Token')
    refresh_token = fields.Char(string='Refresh Token')
    token_expiry = fields.Datetime(string='Token Expiry')
    callback_url = fields.Char(string='Callback URL', default='https://your-odoo-domain/zalo/callback')
    state = fields.Selection([('draft', 'Draft'), ('connected', 'Connected')], default='draft', string='Status')

    def get_auth_url(self):
        if not self.app_id or not self.callback_url:
            raise ValueError("Please set App ID and Callback URL first!")
        params = {
            'app_id': self.app_id,
            'redirect_uri': self.callback_url,
            'state': 'zalo_oa_connect'
        }
        return f"https://oauth.zaloapp.com/v4/oa/permission?{urlencode(params)}"

    def action_connect_zalo(self):
        auth_url = self.get_auth_url()
        return {
            'type': 'ir.actions.act_url',
            'url': auth_url,
            'target': 'new',
        }

    def action_disconnect(self):
        self.write({
            'access_token': False,
            'refresh_token': False,
            'token_expiry': False,
            'state': 'draft'
        })

    @api.model
    def process_callback(self, code, state):
        config = self.search([], limit=1)
        if not config:
            config = self.create({'name': 'Zalo OA Config'})
        
        if state != 'zalo_oa_connect':
            raise ValueError("Invalid state parameter!")
        
        url = "https://oauth.zaloapp.com/v4/oa/access_token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "code": code,
            "app_id": config.app_id,
            "grant_type": "authorization_code",
            "secret_key": config.secret_key,
        }
        response = requests.post(url, headers=headers, data=data)
        result = response.json()
        
        if 'access_token' in result:
            config.write({
                'access_token': result['access_token'],
                'refresh_token': result.get('refresh_token'),
                'token_expiry': fields.Datetime.from_timestamp(fields.Datetime.now().timestamp() + int(result.get('expires_in', 3600))),
                'state': 'connected'
            })
            _logger.info("Successfully connected to Zalo OA")
        else:
            raise ValueError(f"Failed to get token: {result.get('error_description', 'Unknown error')}")

    @api.model
    def get_valid_access_token(self):
        config = self.search([], limit=1)
        if not config:
            raise ValueError("Please configure Zalo OA settings first!")
        
        if not config.access_token or (config.token_expiry and fields.Datetime.now() > config.token_expiry):
            config.refresh_access_token()
        return config.access_token

    def refresh_access_token(self):
        url = "https://oauth.zaloapp.com/v4/oa/access_token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "refresh_token": self.refresh_token,
            "app_id": self.app_id,
            "grant_type": "refresh_token",
        }
        response = requests.post(url, headers=headers, data=data)
        result = response.json()
        
        if 'access_token' in result:
            self.write({
                'access_token': result['access_token'],
                'refresh_token': result.get('refresh_token', self.refresh_token),
                'token_expiry': fields.Datetime.from_timestamp(fields.Datetime.now().timestamp() + int(result.get('expires_in', 3600))),
            })
        else:
            raise ValueError(f"Failed to refresh token: {result.get('error_description', 'Unknown error')}")