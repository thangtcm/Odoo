from odoo import models, fields, api
import requests
import logging

_logger = logging.getLogger(__name__)
class ZaloMessage(models.Model):
    _name = 'zalo.message'
    _description = 'Zalo Message'

    user_id = fields.Char(string='Zalo User ID', required=True)
    phone = fields.Char(string='Phone Number')
    message = fields.Text(string='Message Content', required=True)
    timestamp = fields.Datetime(string='Timestamp', default=fields.Datetime.now)
    partner_id = fields.Many2one('res.partner', string='Customer', ondelete='set null')

    @api.model
    def process_new_message(self, user_id, phone, message):
        """Xử lý tin nhắn mới: tạo khách hàng nếu chưa có, lưu tin nhắn"""
        # Kiểm tra xem user_id đã tồn tại trong hệ thống chưa
        partner = self.env['res.partner'].search([('zalo_user_id', '=', user_id)], limit=1)
        
        if not partner:
            # Tạo khách hàng mới nếu chưa có
            partner_vals = {
                'name': f"Khách Zalo - {phone or user_id}",
                'phone': phone,
                'zalo_user_id': user_id,  # Lưu user_id để nhận diện sau này
            }
            partner = self.env['res.partner'].create(partner_vals)
            _logger.info(f"Created new customer: {partner.name}")

        # Lưu tin nhắn
        self.create({
            'user_id': user_id,
            'phone': phone,
            'message': message,
            'partner_id': partner.id,
        })

    def send_message(self, message):
        """Gửi tin nhắn từ Odoo qua Zalo OA"""
        access_token = self.env['zalo.config'].get_valid_access_token()
        url = "https://openapi.zalo.me/v2.0/oa/message"
        headers = {"access_token": access_token}
        payload = {
            "recipient": {"user_id": self.user_id},
            "message": {"text": message}
        }
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code != 200:
            raise ValueError(f"Failed to send message: {response.text}")