"""Link previews: every public page describes itself with Open Graph tags."""

import re
import tempfile

from django.template import Context, Template, TemplateSyntaxError
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.accounts.models import User
from apps.core.tests.test_performance import jpeg
from apps.explore.models import Place, PlaceImage


class LinkPreviewTests(TestCase):
    def tags(self, url):
        html = self.client.get(url).content.decode()
        tags = dict(
            re.findall(r'<meta (?:property|name)="([^"]+)" content="([^"]*)"', html)
        )
        tags["<title>"] = re.search(r"<title>(.*?)</title>", html)[1]
        return tags

    def test_public_pages_have_their_own_preview(self):
        names = ("core:landing", "explore:explore", "news:news_list", "core:about")
        seen = set()
        for name in names:
            with self.subTest(name):
                tags = self.tags(reverse(name))
                self.assertEqual(tags["og:title"], tags["<title>"])
                self.assertEqual(tags["og:description"], tags["description"])
                self.assertEqual(tags["og:url"], f"http://testserver{reverse(name)}")
                self.assertRegex(
                    tags["og:image"], r"^http://testserver/static/images/social/share"
                )
                seen.add(tags["og:description"])
        self.assertEqual(len(seen), len(names))

    def test_place_preview_uses_its_photo_and_escapes_text(self):
        owner = User.objects.create_user("owner", password="x")
        place = Place.objects.create(
            name='Bar "do" <Zé>',
            description='Um "bar" & mais',
            address="a",
            created_by=owner,
            is_approved=True,
        )
        url = reverse("explore:place_detail", args=[place.pk])
        self.assertIn("/static/images/social/share", self.tags(url)["og:image"])
        with (
            tempfile.TemporaryDirectory() as media,
            override_settings(MEDIA_ROOT=media),
        ):
            PlaceImage.objects.create(
                place=place, image=jpeg(1400, 700), is_primary=True
            )
            tags = self.tags(url)
        self.assertRegex(
            tags["og:image"], r"^http://testserver/media/thumbs/share/\S+\.jpg$"
        )
        self.assertIn("&quot;do&quot; &lt;Zé&gt;", tags["og:title"])
        self.assertEqual(tags["og:description"], "Um &quot;bar&quot; &amp; mais")

    def test_absolute_url_keeps_a_full_url(self):
        request = self.client.get(reverse("core:about")).wsgi_request
        html = Template(
            "{% load social %}{% absolute_url 'https://cdn.example/a.jpg' %}"
        ).render(Context({"request": request}))
        self.assertEqual(html, "https://cdn.example/a.jpg")

    def test_capture_needs_a_name(self):
        for tag in ("{% capture %}", "{% capture to x %}"):
            with self.assertRaises(TemplateSyntaxError):
                Template("{% load social %}" + tag + "{% endcapture %}")
