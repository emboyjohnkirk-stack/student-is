from django.core.management.base import BaseCommand

from students.repositories import get_student_repository

SAMPLES = [
    ("2026-0001", "Juan", "Dela Cruz", "juan@example.com", "BSIT", 3),
    ("2026-0002", "Maria", "Santos", "maria@example.com", "BSCS", 2),
    ("2026-0003", "Pedro", "Reyes", "pedro@example.com", "BSIS", 1),
    ("2026-0004", "Ana", "Garcia", "ana@example.com", "BSCE", 4),
]


class Command(BaseCommand):
    help = "Insert sample students (skips existing IDs)."

    def handle(self, *args, **options):
        repo = get_student_repository()
        added = 0
        for sid, fn, ln, email, course, year in SAMPLES:
            if not repo.search(sid).exists():
                repo.create(student_id=sid, first_name=fn, last_name=ln, email=email,
                            course=course, year_level=year)
                added += 1
        self.stdout.write(self.style.SUCCESS(f"Seeded {added} student(s)."))
