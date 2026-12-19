# Software Design Pattern Implementation

## 1. Selected Design Pattern
**Repository Pattern** (with Django's built-in MVT/MVC structure around it).

## 2. Purpose
The Repository pattern places a collection-like interface between the business/controller logic and the data source. All data-access operations (query, create, update, delete) are in one place, so the rest of the application does not know how or where data is stored.

## 3. Reason for Selection
- The Student Information System is data-centric: nearly every feature reads or writes student records.
- Without it, `Student.objects...` queries would be scattered across views. Search rules, filtering, and statistics would be duplicated and hard to change.
- The pattern is listed in the project guide as suitable for student information systems.
- It makes testing easier: the repository can be tested alone, or replaced by a fake.

## 4. Implementation
| Component | File | Role |
|---|---|---|
| Model | `students/models.py` | Defines the `Student` data structure only |
| Repository interface | `students/repositories.py` → `BaseStudentRepository` | Abstract contract (abstract methods) |
| Concrete repository | `students/repositories.py` → `DjangoStudentRepository` | Implements the contract using the Django ORM / PostgreSQL |
| Provider function | `get_student_repository()` | One place that chooses the implementation |
| Controller | `students/views.py` | Calls only `repo.*` methods |
| View | `students/templates/` | Renders data |

Flow: Browser → View function → `repo.search()` → ORM → PostgreSQL container → results back up to the template.

## 5. Code Implementation

**Interface (contract):**
```python
class BaseStudentRepository(ABC):
    @abstractmethod
    def get_all(self): ...
    @abstractmethod
    def search(self, query="", course=""): ...
    @abstractmethod
    def create(self, **data): ...
    # get_by_id, update, delete, count_by_course ...
```

**Concrete repository (all queries live here):**
```python
class DjangoStudentRepository(BaseStudentRepository):
    def search(self, query="", course=""):
        qs = Student.objects.all()
        if query:
            qs = qs.filter(
                Q(first_name__icontains=query) | Q(last_name__icontains=query)
                | Q(student_id__icontains=query) | Q(email__icontains=query)
            )
        if course:
            qs = qs.filter(course=course)
        return qs
```

**Provider:**
```python
def get_student_repository() -> BaseStudentRepository:
    return DjangoStudentRepository()
```

**View uses the repository, never the ORM:**
```python
repo = get_student_repository()

@login_required
def student_list(request):
    page = Paginator(repo.search(query, course), 10).get_page(request.GET.get("page"))
    ...
```
Explanation: `student_list` does not know how searching is done. If search rules change, only `DjangoStudentRepository.search()` is edited.

## 6. Architecture / Diagram
```mermaid
classDiagram
    class Student {
        +student_id
        +first_name
        +last_name
        +email
        +course
    }
    class BaseStudentRepository {
        <<abstract>>
        +get_all()
        +get_by_id(pk)
        +search(query, course)
        +create(**data)
        +update(student, **data)
        +delete(student)
        +count_by_course()
    }
    class DjangoStudentRepository {
        +search(query, course)
        +create(**data)
    }
    class Views {
        +student_list()
        +student_create()
        +student_update()
        +student_delete()
    }
    BaseStudentRepository <|-- DjangoStudentRepository
    DjangoStudentRepository ..> Student : queries
    Views ..> BaseStudentRepository : depends on
    DjangoStudentRepository --> PostgreSQL
```
Text version:
```
Browser -> Views (Controller) -> BaseStudentRepository <|-- DjangoStudentRepository -> Student model -> PostgreSQL (db container)
```


## 7. Benefits and Limitations
**Benefits**
- *Organization:* data access is in one file, views stay short.
- *Maintainability:* a query change is made in one place.
- *Flexibility:* the data source can be swapped (another database, an API, a fake) by writing a new class with the same interface.
- *Reusability:* any view or service can reuse `search()` or `count_by_course()`.
- *Testability:* `RepositoryTests` in `students/tests.py` test data logic separately from HTTP.

**Limitations**
- Extra layer of code (more files and boilerplate) for a small app.
- Django's ORM already behaves like a repository, so for simple CRUD this adds indirection.
- Methods must be added to the repository for every new kind of query.
