from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    estate_commission = fields.Float("Real Estate Commission (%)", default=6.0)
