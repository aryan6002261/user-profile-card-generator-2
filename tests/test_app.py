"""Tests for the User Profile Card Generator Flask backend and POST flows."""

from __future__ import annotations

import unittest

from app import app


class ProfileCardAppTests(unittest.TestCase):
    """Integration tests covering GET/POST routes and backend validation."""

    def setUp(self) -> None:
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_get_home_renders_bootstrap_form(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn("bootstrap@5.3.3", html)
        self.assertIn('id="profileForm"', html)
        self.assertIn("Generate Profile Card", html)

    def test_health_endpoint(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_static_assets_served(self) -> None:
        css_res = self.client.get("/static/css/style.css")
        js_res = self.client.get("/static/js/app.js")
        self.assertEqual(css_res.status_code, 200)
        self.assertEqual(js_res.status_code, 200)
        css_res.close()
        js_res.close()

    def test_api_post_valid_json_processes_and_renders_card(self) -> None:
        payload = {
            "name": "  Maya   Lin ",
            "role": "Product Designer",
            "bio": "Designing accessible interfaces and clean developer tools.",
            "image_url": "https://example.com/maya.jpg",
            "location": "San Francisco, CA",
            "website": "mayalin.design",
            "skills": "Figma, Bootstrap, CSS, css, Accessibility, HTML",
            "theme": "indigo",
        }
        response = self.client.post("/api/profile", json=payload)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["ok"])

        profile = data["profile"]
        self.assertEqual(profile["name"], "Maya Lin")
        self.assertEqual(profile["initials"], "ML")
        self.assertEqual(profile["handle"], "@maya.lin")
        self.assertEqual(profile["website"], "https://mayalin.design")
        self.assertEqual(profile["website_label"], "mayalin.design")
        self.assertEqual(profile["skills"], ["Figma", "Bootstrap", "CSS", "Accessibility", "HTML"])
        self.assertEqual(profile["theme"], "indigo")
        self.assertGreater(profile["bio_words"], 0)

        card_html = data["card_html"]
        self.assertIn("Maya Lin", card_html)
        self.assertIn("@maya.lin", card_html)
        self.assertIn("https://example.com/maya.jpg", card_html)
        self.assertIn("profile-banner-indigo", card_html)

    def test_api_post_without_image_uses_initials_only(self) -> None:
        response = self.client.post(
            "/api/profile",
            json={
                "name": "Aarav",
                "bio": "Backend engineer exploring serverless Python apps.",
                "image_url": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["profile"]["initials"], "AA")
        self.assertNotIn("<img", data["card_html"])
        self.assertIn(">AA<", data["card_html"])

    def test_api_post_rejects_invalid_fields_and_unsafe_urls(self) -> None:
        response = self.client.post(
            "/api/profile",
            json={
                "name": "A",
                "bio": "Hi",
                "image_url": "javascript:alert(1)",
                "website": "javascript:void(0)",
            },
        )
        self.assertEqual(response.status_code, 400)
        data = response.get_json()
        self.assertFalse(data["ok"])
        self.assertIn("name", data["errors"])
        self.assertIn("bio", data["errors"])
        self.assertIn("image_url", data["errors"])
        self.assertIn("website", data["errors"])

    def test_api_post_escapes_html_in_card_output(self) -> None:
        response = self.client.post(
            "/api/profile",
            json={
                "name": "<script>alert(1)</script> Jane",
                "bio": "Hello <b>world</b> & friends!",
            },
        )
        self.assertEqual(response.status_code, 200)
        card_html = response.get_json()["card_html"]
        self.assertNotIn("<script>alert(1)</script>", card_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", card_html)
        self.assertNotIn("<b>world</b>", card_html)

    def test_standard_html_form_post_works(self) -> None:
        valid_res = self.client.post(
            "/",
            data={
                "name": "Riya Kapoor",
                "bio": "Full-stack developer building Flask applications on Vercel.",
                "theme": "emerald",
            },
        )
        self.assertEqual(valid_res.status_code, 200)
        valid_html = valid_res.get_data(as_text=True)
        self.assertIn("200 OK:", valid_html)
        self.assertIn("Riya Kapoor", valid_html)
        self.assertIn("profile-banner-emerald", valid_html)

        invalid_res = self.client.post("/", data={"name": "", "bio": ""})
        self.assertEqual(invalid_res.status_code, 400)
        invalid_html = invalid_res.get_data(as_text=True)
        self.assertIn("is-invalid", invalid_html)
        self.assertIn("Full name is required.", invalid_html)


if __name__ == "__main__":
    unittest.main()
