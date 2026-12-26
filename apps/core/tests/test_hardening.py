import io
import re
from html.parser import HTMLParser
from unittest import mock

from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.forms import ImageField
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from django_ratelimit import core
from PIL import Image

from apps.accounts.models import User
from apps.core import uploads


class InlineScripts(HTMLParser):
    """Nonce de cada script embutido e os atributos on*= da página."""

    def __init__(self, html):
        super().__init__()
        self.nonces, self.handlers = [], []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and "src" not in attrs:
            self.nonces.append(attrs.get("nonce"))
        self.handlers += [name for name in attrs if name.startswith("on")]


class ContentSecurityPolicyTests(TestCase):
    def test_every_inline_script_carries_the_nonce_of_its_own_response(self):
        user = User.objects.create_user("ana", password="x", is_staff=True)
        self.client.force_login(user)
        seen = set()
        for name in (
            "core:landing",
            "explore:explore",
            "explore:place_create",
            "explore:backlog",
            "core:admin_news_create",
        ):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                policy = response["Content-Security-Policy"]
                nonce = re.search(r"'nonce-([^']+)'", policy)[1]
                seen.add(nonce)
                page = InlineScripts(response.content.decode())
                self.assertEqual(set(page.nonces), {nonce})
                self.assertEqual(page.handlers, [])
        self.assertEqual(len(seen), 5)

    def test_google_maps_is_allowed_only_on_the_place_form(self):
        self.client.force_login(User.objects.create_user("ana", password="x"))
        form = self.client.get(reverse("explore:place_create"))
        self.assertIn("googleapis.com", form["Content-Security-Policy"])
        for name in ("core:landing", "admin:login"):
            policy = self.client.get(reverse(name))["Content-Security-Policy"]
            self.assertNotIn("googleapis.com", policy)
            self.assertNotIn("unsafe-eval", policy)


@override_settings(RATELIMIT_ENABLE=True)
class AdminLoginLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        patcher = mock.patch.object(
            core, "_get_window", autospec=True, return_value=4102444800
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_password_guessing_is_blocked(self):
        url = reverse("admin:login")
        body = {"username": "admin", "password": "errada"}
        for _ in range(20):
            self.assertEqual(self.client.post(url, body).status_code, 200)
        self.assertEqual(self.client.post(url, body).status_code, 429)
        self.assertEqual(self.client.get(url).status_code, 200)


class PhotoUploadTests(SimpleTestCase):
    def upload(self, fmt, size=(4, 4)):
        buffer = io.BytesIO()
        Image.new("RGB", size).save(buffer, fmt)
        # O nome diz .jpg: vale o formato real do arquivo
        return ImageField().clean(SimpleUploadedFile("foto.jpg", buffer.getvalue()))

    def test_common_formats_pass(self):
        for fmt in ("JPEG", "PNG", "WEBP", "GIF"):
            with self.subTest(fmt=fmt):
                photo = self.upload(fmt)
                self.assertIs(uploads.clean_photo(photo), photo)

    def test_other_formats_are_refused_whatever_the_name(self):
        for fmt in ("TIFF", "BMP", "PPM"):
            with self.subTest(fmt=fmt), self.assertRaises(ValidationError):
                uploads.clean_photo(self.upload(fmt))

    def test_oversized_photos_are_refused(self):
        for limit in ("MAX_BYTES", "MAX_PIXELS"):
            with (
                self.subTest(limit=limit),
                mock.patch.object(uploads, limit, new=10),
                self.assertRaises(ValidationError),
            ):
                uploads.clean_photo(self.upload("PNG"))

    def test_saved_photo_is_left_alone(self):
        self.assertIsNone(uploads.clean_photo(None))
