"""
REPOSITORY PATTERN
------------------
All database access for students goes through this module. Views and services
never call Student.objects directly; they depend on the repository interface.
Swapping the data source (e.g. an API or an in-memory fake for tests) only
requires a new class that implements the same methods.
"""
from abc import ABC, abstractmethod

from django.db.models import Count, Q

from .models import Student


class BaseStudentRepository(ABC):
    """Abstract interface (the contract the rest of the app depends on)."""

    @abstractmethod
    def get_all(self): ...

    @abstractmethod
    def get_by_id(self, pk): ...

    @abstractmethod
    def search(self, query="", course=""): ...

    @abstractmethod
    def create(self, **data): ...

    @abstractmethod
    def update(self, student, **data): ...

    @abstractmethod
    def delete(self, student): ...

    @abstractmethod
    def count_by_course(self): ...


class DjangoStudentRepository(BaseStudentRepository):
    """Concrete repository backed by the Django ORM / PostgreSQL."""

    def get_all(self):
        return Student.objects.all()

    def get_by_id(self, pk):
        return Student.objects.filter(pk=pk).first()

    def search(self, query="", course=""):
        qs = Student.objects.all()
        if query:
            qs = qs.filter(
                Q(first_name__icontains=query)
                | Q(last_name__icontains=query)
                | Q(student_id__icontains=query)
                | Q(email__icontains=query)
            )
        if course:
            qs = qs.filter(course=course)
        return qs

    def create(self, **data):
        return Student.objects.create(**data)

    def update(self, student, **data):
        for field, value in data.items():
            setattr(student, field, value)
        student.save()
        return student

    def delete(self, student):
        student.delete()

    def count_by_course(self):
        return list(
            Student.objects.values("course").annotate(total=Count("id")).order_by("course")
        )


def get_student_repository() -> BaseStudentRepository:
    """Single place that decides which repository implementation the app uses."""
    return DjangoStudentRepository()
