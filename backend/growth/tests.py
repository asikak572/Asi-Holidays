from datetime import date, timedelta
from io import StringIO
import os
import tempfile

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from enquiries.models import Enquiry
from packages.models import Package
from growth.models import Offer, PageSEO
from growth.seo import generate


def package(**kw):
    data = dict(title="Munnar Hills", slug="munnar-hills", destination="Munnar", duration_days=4,
                summary="Tea hills and mild weather.", price_from=18000, inclusions="Hotel\nMeals",
                exclusions="Flights", is_published=True)
    data.update(kw)
    return Package.objects.create(**data)


class SEOTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.pkg = package()

    def test_fallback_draft_without_ai_key(self):
        draft, used_ai = generate(self.pkg)
        self.assertFalse(used_ai)
        self.assertLessEqual(len(draft["meta_title"]), 60)
        self.assertLessEqual(len(draft["meta_description"]), 155)

    def test_unapproved_text_is_never_published(self):
        PageSEO.objects.create(slug="munnar-hills", package=self.pkg, meta_title="T", meta_description="D", body="B")
        self.assertEqual(self.api.get("/api/seo/munnar-hills/").status_code, 404)

    def test_approved_text_is_published_and_edits_reset_approval(self):
        page = PageSEO.objects.create(slug="munnar-hills", package=self.pkg, meta_title="T",
                                      meta_description="D", body="B", approved=True)
        self.assertEqual(self.api.get("/api/seo/munnar-hills/").json()["meta_title"], "T")
        page.body = "Changed text"
        page.save()
        page.refresh_from_db()
        self.assertFalse(page.approved)
        self.assertEqual(self.api.get("/api/seo/munnar-hills/").status_code, 404)


class OfferTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        today = timezone.localdate()
        self.live = Offer.objects.create(title="Monsoon sale", slug="monsoon", is_active=True,
                                         valid_until=today + timedelta(days=5))
        Offer.objects.create(title="Old offer", slug="old", is_active=True, valid_until=today - timedelta(days=1))
        Offer.objects.create(title="Draft offer", slug="draft", is_active=False)

    def test_only_live_offers_listed(self):
        slugs = [o["slug"] for o in self.api.get("/api/offers/").json()]
        self.assertEqual(slugs, ["monsoon"])

    def test_views_are_counted(self):
        self.api.get("/api/offers/monsoon/")
        self.api.get("/api/offers/monsoon/")
        self.live.refresh_from_db()
        self.assertEqual(self.live.views, 2)
        self.assertEqual(self.api.get("/api/offers/old/").status_code, 404)

