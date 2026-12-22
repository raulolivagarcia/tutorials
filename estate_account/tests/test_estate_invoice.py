from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class EstateInvoiceTestCase(AccountTestInvoicingCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.user.group_ids |= cls.env.ref("estate.estate_group_manager")
        cls.other_company = cls.setup_other_company(name="Other Agency")["company"]
        cls.buyer = cls.env["res.partner"].create({"name": "Test Buyer"})

    def test_invoice_uses_property_company(self):
        """La factura se crea en la empresa del inmueble, no en la principal."""
        env = self.env(context=dict(self.env.context, allowed_company_ids=[self.env.company.id, self.other_company.id]))
        property = env["estate.property"].create(
            {"name": "Test House", "expected_price": 100000, "company_id": self.other_company.id}
        )
        offer = env["estate.property.offer"].create(
            {"partner_id": self.buyer.id, "property_id": property.id, "price": 95000}
        )
        offer.action_accept()
        property.action_sold()
        invoice = env["account.move"].search([("partner_id", "=", self.buyer.id)])
        self.assertEqual(invoice.company_id, self.other_company)
