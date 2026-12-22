from odoo.exceptions import UserError
from odoo.tests import Form, TransactionCase, tagged


@tagged("post_install", "-at_install")
class EstateTestCase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.buyer = cls.env["res.partner"].create({"name": "Test Buyer"})
        cls.property = cls.env["estate.property"].create(
            {"name": "Test House", "expected_price": 100000}
        )

    def _sell(self):
        offer = self.env["estate.property.offer"].create(
            {"partner_id": self.buyer.id, "property_id": self.property.id, "price": 95000}
        )
        offer.action_accept()
        self.property.action_sold()

    def test_cannot_sell_without_accepted_offer(self):
        """Vender sin oferta aceptada da error."""
        with self.assertRaises(UserError):
            self.property.action_sold()

    def test_sell_marks_as_sold(self):
        """Vender con oferta aceptada deja el inmueble en Sold."""
        self._sell()
        self.assertRecordValues(self.property, [{"state": "sold"}])

    def test_cannot_offer_on_sold_property(self):
        """No se pueden crear ofertas en un inmueble vendido."""
        self._sell()
        with self.assertRaises(UserError):
            self.env["estate.property.offer"].create(
                {"partner_id": self.buyer.id, "property_id": self.property.id, "price": 200000}
            )
   
    def test_cannot_sell_twice(self):
        """No se puede vender dos veces un inmueble ya vendido."""
        self._sell()
        with self.assertRaises(UserError):
            self.property.action_sold()

    def test_cannot_accept_expired_offer(self):
        """No se puede aceptar una oferta caducada."""
        offer = self.env["estate.property.offer"].create(
            {"partner_id": self.buyer.id, "property_id": self.property.id, "price": 95000, "validity": -1}
        )
        with self.assertRaises(UserError):
            offer.action_accept()

    def test_garden_reset(self):
        """Al desmarcar el jardín, se borran el área y la orientación."""
        with Form(self.env["estate.property"]) as form:
            form.name = "Garden House"
            form.expected_price = 100000
            form.garden = True
            self.assertEqual(form.garden_area, 10)
            self.assertEqual(form.garden_orientation, "north")
            form.garden = False
            self.assertEqual(form.garden_area, 0)
            self.assertFalse(form.garden_orientation)
