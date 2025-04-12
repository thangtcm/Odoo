from odoo import http
from odoo.http import request
import logging
import hashlib

_logger = logging.getLogger(__name__)

class ZaloController(http.Controller):
    @http.route('/zalo/webhook', type='json', auth='public', methods=['POST'])
    def zalo_webhook(self):
        # [Giữ nguyên code webhook hiện tại]
        data = request.jsonrequest
        _logger.debug(f"Received Zalo webhook: {data}")
        
        signature = request.headers.get('X-ZEvent-Signature')
        if not signature:
            _logger.error("Missing X-ZEvent-Signature")
            return {'error': 'Missing signature'}, 403

        config = request.env['zalo.config'].sudo().search([], limit=1)
        if not config or not config.secret_key:
            _logger.error("Zalo OA configuration missing")
            return {'error': 'Configuration error'}, 500

        raw_data = request.get_data(as_text=True)
        mac = "mac=" + hashlib.sha256(f"{data.get('app_id')}{raw_data}{data.get('timestamp')}{config.secret_key}".encode()).hexdigest()
        if mac != signature:
            _logger.error("Invalid webhook signature")
            return {'error': 'Invalid signature'}, 403

        event_name = data.get('event_name')
        user_id = data.get('user_id')
        
        if event_name == 'user_send_text':
            phone = data.get('sender', {}).get('phone')
            message = data.get('message', {}).get('text')
            if user_id and message:
                request.env['zalo.message'].sudo().process_new_message(user_id, phone, message, 'text')
                return {'status': 'success'}
        return {'status': 'success'}

    @http.route('/zalo/callback', type='http', auth='public', methods=['GET'])
    def zalo_callback(self, code=None, state=None, **kwargs):
        """Xử lý callback từ Zalo sau khi xác thực"""
        if not code or not state:
            return "Error: Missing code or state parameter"
        
        try:
            request.env['zalo.config'].sudo().process_callback(code, state)
            return "Successfully connected to Zalo OA. You can close this window and return to Odoo."
        except Exception as e:
            _logger.error(f"Error in Zalo callback: {str(e)}")
            return f"Error: {str(e)}"