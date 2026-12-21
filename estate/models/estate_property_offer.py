from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Real Estate Property Offer"
    _order = "price desc"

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
    property_type_id = fields.Many2one(related="property_id.property_type_id", store=True)
    currency_id = fields.Many2one(related="property_id.currency_id")
    validity = fields.Integer("Validity (days)", default=7)
    date_deadline = fields.Date(
        "Deadline",
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
    )

    _check_price = models.Constraint(
        "CHECK(price > 0)",
        "The offer price must be strictly positive.",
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

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("property_id"):
                raise UserError(_("Create the offer from the property it belongs to."))
            estate = self.env["estate.property"].browse(vals["property_id"])
            if estate.state == "sold":
                raise UserError(_("You cannot create an offer for a sold property."))
            if estate.state == "cancelled":
                raise UserError(_("You cannot create an offer for a cancelled property."))
            if estate.state == "offer_accepted":
                raise UserError(_("This property already has an accepted offer."))
            if vals.get("price", 0) < estate.best_price:
                raise UserError(_("The offer must be at least %s.", estate.best_price))
            estate.state = "offer_received"
        return super().create(vals_list)

    def unlink(self):
        for offer in self:
            estate = offer.property_id
            if offer.status == "accepted" and estate.state == "sold":
                raise UserError(_("You cannot delete the accepted offer of a sold property."))
            if offer.status == "accepted" and estate.state == "offer_accepted":
                other_offers = estate.offer_ids - self
                estate.buyer_id = False
                estate.selling_price = 0
                estate.state = "offer_received" if other_offers else "new"
        return super().unlink()

    def action_accept(self):
        for offer in self:
            other_offers = offer.property_id.offer_ids - offer
            if "accepted" in other_offers.mapped("status"):
                raise UserError(_("Another offer has already been accepted."))
            if offer.date_deadline < fields.Date.context_today(offer):
                raise UserError(_("This offer has expired."))
            offer.status = "accepted"
            offer.property_id.buyer_id = offer.partner_id
            offer.property_id.selling_price = offer.price
            offer.property_id.state = "offer_accepted"
            offer.property_id.message_post(body=_("Offer accepted: %s", offer.partner_id.name))
        return True

    def action_refuse(self):
        for offer in self:
            offer.status = "refused"
        return True
