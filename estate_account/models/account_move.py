from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_open_pdf(self):
        self.ensure_one()
        report = self.env["account.move.send"]._get_default_pdf_report_id(self)
        return {
            "type": "ir.actions.act_url",
            "url": f"/report/pdf/{report.report_name}/{self.id}",
            "target": "new",
        }
