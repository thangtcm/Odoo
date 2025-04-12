from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    zalo_user_id = fields.Char(string='Zalo User ID', index=True)  # Thêm trường để nhận diện khách hàng qua user_id
    zalo_message_ids = fields.One2many('zalo.message', 'partner_id', string='Zalo Messages')