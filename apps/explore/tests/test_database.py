"""O que o banco garante sozinho, a moderação em lote e a busca."""

from unittest import skipUnless

from django.db import IntegrityError, connection, transaction
from django.test import TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.explore.models import (
    Category,
    Favorite,
    Place,
    PlaceApproval,
    PlaceImage,
    PlaceReview,
)


class Data(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("ana", password="x")
        cls.staff = User.objects.create_user("mod", password="x", is_staff=True)

    def place(self, name="Lugar", **fields):
        fields.setdefault("is_approved", True)
        fields.setdefault("description", "d")
        return Place.objects.create(
            name=name, address="Rua A", created_by=self.user, **fields
        )


class ConstraintTests(Data):
    def assert_refused(self, write):
        with self.assertRaises(IntegrityError), transaction.atomic():
            write()

    def test_rating_outside_1_to_5(self):
        place = self.place()
        for rating in (0, 6):
            with self.subTest(rating=rating):
                self.assert_refused(
                    lambda rating=rating: PlaceReview.objects.create(
                        place=place, user=self.user, rating=rating, comment="c"
                    )
                )

    def test_second_review_or_favorite_of_the_same_place(self):
        place = self.place()
        for model, fields in (
            (PlaceReview, {"rating": 5, "comment": "c"}),
            (Favorite, {}),
        ):
            with self.subTest(model=model.__name__):
                model.objects.create(place=place, user=self.user, **fields)
                self.assert_refused(
                    lambda model=model, fields=fields: model.objects.create(
                        place=place, user=self.user, **fields
                    )
                )

    def test_two_primary_photos(self):
        place = self.place()
        for name in "ab":
            PlaceImage.objects.create(place=place, image=f"{name}.webp")
        self.assert_refused(lambda: place.images.update(is_primary=True))


class ModerationTests(Data):
    def test_a_batch_takes_the_same_queries_as_one_place(self):
        def pending(count):
            names = [f"{count}-{i}" for i in range(count)]
            for name in names:
                self.place(name, is_approved=False)
            return Place.objects.filter(name__in=names, is_approved=False)

        for count in (1, 5):
            places = pending(count)
            # savepoint, leitura com trava, histórico, lugares, fim do savepoint
            with self.subTest(count=count), self.assertNumQueries(5):
                recorded = PlaceApproval.record(
                    places, self.staff, PlaceApproval.ActionType.APPROVE
                )
            self.assertEqual(recorded, count)
        self.assertEqual(Place.objects.filter(is_approved=True).count(), 6)
        self.assertEqual(PlaceApproval.objects.count(), 6)

    def test_requesting_changes_is_recorded_and_changes_nothing(self):
        place = self.place(is_approved=False)
        PlaceApproval.record(
            Place.objects.filter(pk=place.pk),
            self.staff,
            PlaceApproval.ActionType.REQUEST_CHANGES,
            "Falta o endereço",
        )
        before = place.updated_at
        place.refresh_from_db()
        self.assertFalse(place.is_approved)
        self.assertTrue(place.is_active)
        self.assertEqual(place.updated_at, before)
        self.assertEqual(place.approval_history.get().comments, "Falta o endereço")

    def test_status_cards_count_every_group(self):
        self.place("a", is_featured=True)
        self.place("b", is_approved=False)
        self.place("c", is_approved=False, is_active=False)
        self.client.force_login(self.staff)
        response = self.client.get(reverse("explore:backlog"))
        counts = {key: n for key, _, n, *_ in response.context["status_cards"]}
        self.assertEqual(
            counts,
            {"all": 3, "pending": 1, "approved": 1, "featured": 1, "rejected": 1},
        )


class SearchTests(Data):
    def names(self, query):
        return set(Place.objects.search(query).values_list("name", flat=True))

    def test_matches_part_of_a_word_translations_and_categories(self):
        beach = self.place("Praia do Francês", translations={"en": {"name": "Beach"}})
        beach.categories.add(
            Category.objects.create(name="Litoral", slug="litoral"),
            Category.objects.create(name="Litoral sul", slug="litoral-sul"),
        )
        self.place("Museu")
        for query in ("Franc", "beach", "litoral"):
            with self.subTest(query=query):
                self.assertEqual(self.names(query), {"Praia do Francês"})
                self.assertEqual(Place.objects.search(query).count(), 1)

    def test_keeps_the_filters_and_ratings_of_the_queryset(self):
        place = self.place("Praia A")
        self.place("Praia B", is_approved=False)
        place.categories.set(
            Category.objects.create(name=f"Praia {i}", slug=f"p{i}") for i in range(2)
        )
        PlaceReview.objects.create(place=place, user=self.user, rating=4, comment="c")
        found = Place.objects.public().search("praia").with_ratings().get()
        self.assertEqual((found.name, found.rating_count), ("Praia A", 1))

    def test_wildcards_are_plain_text(self):
        self.place("Praia")
        for query in ("%", "_", "'", "\\"):
            with self.subTest(query=query):
                self.assertEqual(self.names(query), set())

    @skipUnless(connection.vendor == "postgresql", "usa a extensão unaccent")
    def test_postgres_ignores_accents(self):
        self.place(
            "Praia de Itaipuaçu",
            translations={"es": {"description": "Arena clara y excursión"}},
        )
        self.place("Museu")
        for query in ("itaipuacu", "Itaipúaçu", "excursion"):
            with self.subTest(query=query):
                self.assertEqual(self.names(query), {"Praia de Itaipuaçu"})
