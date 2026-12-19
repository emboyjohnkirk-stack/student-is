"""CONTROLLER layer (Django views). Talks to the repository, never the ORM."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import redirect, render

from .forms import StudentForm
from .models import Student
from .repositories import get_student_repository

repo = get_student_repository()


def _get_or_404(pk):
    student = repo.get_by_id(pk)
    if student is None:
        raise Http404("Student not found")
    return student


@login_required
def student_list(request):
    query = request.GET.get("q", "").strip()
    course = request.GET.get("course", "")
    page = Paginator(repo.search(query, course), 10).get_page(request.GET.get("page"))
    return render(request, "students/student_list.html", {
        "page": page, "query": query, "course": course,
        "courses": Student.COURSE_CHOICES, "stats": repo.count_by_course(),
    })


@login_required
def student_detail(request, pk):
    return render(request, "students/student_detail.html", {"student": _get_or_404(pk)})


@login_required
def student_create(request):
    form = StudentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        student = repo.create(**form.cleaned_data)
        messages.success(request, f"{student.full_name} was registered.")
        return redirect("student-detail", pk=student.pk)
    return render(request, "students/student_form.html", {"form": form, "title": "Register Student"})


@login_required
def student_update(request, pk):
    student = _get_or_404(pk)
    form = StudentForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        repo.update(student, **form.cleaned_data)
        messages.success(request, "Student record updated.")
        return redirect("student-detail", pk=student.pk)
    return render(request, "students/student_form.html", {"form": form, "title": "Edit Student"})


@login_required
def student_delete(request, pk):
    student = _get_or_404(pk)
    if request.method == "POST":
        repo.delete(student)
        messages.success(request, "Student record deleted.")
        return redirect("student-list")
    return render(request, "students/student_confirm_delete.html", {"student": student})
