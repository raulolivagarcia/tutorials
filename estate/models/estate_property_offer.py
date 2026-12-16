from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", required=True)
    property_id = fields.Many2one("estate.property", required=True)
    validity = fields.Integer("Validity (days)", default=7)
    date_deadline = fields.Date(
        "Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
        for offer in self:
            start = fields.Date.to_date(offer.create_date) or fields.Date.today()
            offer.date_deadline = start + relativedelta(days=offer.validity)

    def _inverse_date_deadline(self):
        for offer in self:
            start = fields.Date.to_date(offer.create_date) or fields.Date.today()
            deadline = offer.date_deadline or start
            offer.validity = (deadline - start).days