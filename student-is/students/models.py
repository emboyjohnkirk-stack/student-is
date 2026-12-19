"""MODEL layer: data structure only. No queries live here."""
from django.db import models


class Student(models.Model):
    COURSE_CHOICES = [
        ("BSIT", "BS Information Technology"),
        ("BSCS", "BS Computer Science"),
        ("BSIS", "BS Information Systems"),
        ("BSCE", "BS Computer Engineering"),
    ]
    YEAR_CHOICES = [(1, "1st Year"), (2, "2nd Year"), (3, "3rd Year"), (4, "4th Year")]

    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    course = models.CharField(max_length=10, choices=COURSE_CHOICES)
    year_level = models.PositiveSmallIntegerField(choices=YEAR_CHOICES, default=1)
    birth_date = models.DateField(null=True, blank=True)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.student_id} - {self.full_name}"
