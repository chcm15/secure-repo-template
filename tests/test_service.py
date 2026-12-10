import unittest
from http import HTTPStatus

from app.service import greeting, route


class GreetingTests(unittest.TestCase):
    def test_valid_name(self):
        self.assertEqual(greeting("  Ana Lúcia "), {"mensagem": "Olá, Ana Lúcia!"})

    def test_rejects_markup_and_long_input(self):
        for bad in ["<script>", "a" * 41, "", "nome; drop"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                greeting(bad)


class RouteTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(route("/health"), (HTTPStatus.OK, {"status": "ok"}))

    def test_greeting_route(self):
        status, body = route("/saudacao?nome=Bruno")
        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(body["mensagem"], "Olá, Bruno!")

    def test_invalid_input_is_400(self):
        status, _ = route("/saudacao?nome=%3Cb%3E")
        self.assertEqual(status, HTTPStatus.BAD_REQUEST)

    def test_unknown_route_is_404(self):
        status, _ = route("/admin")
        self.assertEqual(status, HTTPStatus.NOT_FOUND)


if __name__ == "__main__":
    unittest.main()
