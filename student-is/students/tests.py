"""Automated tests: repository layer (3) and views (2)."""
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .repositories import get_student_repository


def sample(n=1, **overrides):
    data = {
        "student_id": f"2026-{n:04d}",
        "first_name": "Juan",
        "last_name": f"Dela Cruz{n}",
        "email": f"juan{n}@example.com",
        "course": "BSIT",
        "year_level": 1,
    }
    data.update(overrides)
    return data


class RepositoryTests(TestCase):
    """The repository is tested on its own, without the HTTP layer."""

    def setUp(self):
        self.repo = get_student_repository()

    def test_create_and_get(self):
        student = self.repo.create(**sample())
        self.assertEqual(self.repo.get_by_id(student.pk).student_id, "2026-0001")

    def test_search_and_filter(self):
        self.repo.create(**sample(1))
        self.repo.create(**sample(2, first_name="Maria", course="BSCS"))
        self.assertEqual(self.repo.search("maria").count(), 1)
        self.assertEqual(self.repo.search(course="BSIT").count(), 1)

    def test_update_delete_and_count(self):
        student = self.repo.create(**sample())
        self.repo.update(student, first_name="Pedro")
        self.assertEqual(self.repo.get_by_id(student.pk).first_name, "Pedro")
        self.assertEqual(self.repo.count_by_course()[0]["total"], 1)
        self.repo.delete(student)
        self.assertIsNone(self.repo.get_by_id(student.pk))


class ViewTests(TestCase):
    """The views are tested through the Django test client."""

    def setUp(self):
        User.objects.create_user("staff", password="pass12345!")
        self.client.login(username="staff", password="pass12345!")
        self.repo = get_student_repository()

    def test_login_required(self):
        self.client.logout()
        response = self.client.get(reverse("student-list"))
        self.assertEqual(response.status_code, 302)

    def test_crud_flow(self):
        # Create
        response = self.client.post(reverse("student-create"), sample())
        self.assertEqual(response.status_code, 302)
        self.assertContains(self.client.get(reverse("student-list")), "Dela Cruz1")

        # Look the record up through the repository (no hard-coded primary key)
        student = self.repo.search("2026-0001").first()
        self.assertIsNotNone(student)

        # Update
        response = self.client.post(
            reverse("student-update", args=[student.pk]), sample(first_name="Pedro")
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.repo.get_by_id(student.pk).first_name, "Pedro")

        # Delete
        response = self.client.post(reverse("student-delete", args=[student.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIsNone(self.repo.get_by_id(student.pk))
