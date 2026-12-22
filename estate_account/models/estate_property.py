from odoo import _, Command, models


class EstateProperty(models.Model):
    _inherit = "estate.property"

    def action_sold(self):
        for record in self:
            record.check_access("write")
            self.env["account.move"].sudo().create(
                {
                    "partner_id": record.buyer_id.id,
                    "move_type": "out_invoice",
                    "company_id": record.company_id.id,
                    "invoice_line_ids": [
                        Command.create(
                            {
                                "name": record.name,
                                "quantity": 1,
                                "price_unit": record.selling_price * record.company_id.estate_commission / 100,
                            }
                        ),
                        Command.create(
                            {
                                "name": _("Administrative fees"),
                                "quantity": 1,
                                "price_unit": 100.0,
                            }
                        ),
                    ],
                }
            )
        return super().action_sold()
