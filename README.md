# Mapping Design to Code: Student Class Diagram

**Course:** AII003 | Software Engineering | Priscilla Olawale

**Student:** Gülşah Gümüş | 20221903

This project maps a UML class diagram of a student system to Python code.

## Class Diagram

```mermaid
classDiagram
    class Person {
        <<abstract>>
        -person_id: str
        -name: str
        -email: str
        +get_role()* str
    }
    class Student {
        +student_number: str
        +MAX_SEMESTER_CREDITS: int
        +enroll(course, semester) Enrollment
        +drop(course, semester) void
        +assign_grade(course, semester, grade) void
        +calculate_gpa(semester) float
        +earned_credits() int
        +transcript() Transcript
    }
    class Instructor {
        +assign_course(course) void
        +submit_grade(student, course, semester, grade) void
    }
    class Department {
        +code: str
        +name: str
        +add_course(course) void
    }
    class Course {
        +code: str
        +title: str
        +credits: int
        +capacity: int
        +is_full(semester) bool
    }
    class Enrollment {
        +semester: str
        +enrolled_on: date
        +grade: Grade
        +status: EnrollmentStatus
        +assign_grade(grade) void
    }
    class Grade {
        <<enumeration>>
        AA BA BB CB CC DC DD FF
    }
    class EnrollmentStatus {
        <<enumeration>>
        ACTIVE PASSED FAILED
    }
    class Transcript {
        +render() str
    }

    Person <|-- Student
    Person <|-- Instructor
    Department "1" o-- "0..*" Student
    Department "1" o-- "0..*" Instructor
    Department "1" o-- "0..*" Course
    Instructor "0..1" --> "0..*" Course : teaches
    Course "0..*" --> "0..*" Course : prerequisites
    Student "1" --> "0..*" Enrollment
    Course "1" --> "0..*" Enrollment
    Enrollment --> Grade
    Enrollment --> EnrollmentStatus
    Student ..> Transcript : creates
```

## Design-to-Code Mapping

| UML element | Code |
| --- | --- |
| Class | Python `class`, one module per main class |
| Abstract class `Person` | `ABC` with an `@abstractmethod` |
| Private attribute (`-`) | `_attribute` with a read-only `@property` |
| Public attribute (`+`) | Instance attribute |
| Operation | Method |
| Inheritance | `class Student(Person)`, `class Instructor(Person)` |
| Polymorphism | Each subclass implements `get_role()` |
| Aggregation with `Department` | `Department` keeps lists of existing objects |
| Association class `Enrollment` | Holds student, course, semester, and grade |
| Self-association | `Course.prerequisites` |
| Enumeration | `Grade` and `EnrollmentStatus` use `Enum` |
| Dependency | `Student.transcript()` creates a `Transcript` |
| Multiplicity `0..*` | `list` |
| Multiplicity `1` | Required constructor argument |

## Business Rules

- A student cannot enroll twice in the same course in one semester.
- Course capacity is checked per semester.
- Prerequisites must be passed before enrollment.
- A student can take at most 30 credits per semester.
- A failed course can be retaken, and only the latest grade counts in the GPA.
- A passed course cannot be retaken, and a graded course cannot be dropped.
- Only the course instructor can submit a grade.

## Student API (HTTP)

A simple REST-style API for the `Student` class, built with Python's standard library
(`http.server`), so no packages need to be installed. Data is kept in memory. The server
starts with three sample courses: AII101, AII102 (requires AII101) and AII003.

| Method | Path | Description | Success |
| --- | --- | --- | --- |
| GET | `/` | List all endpoints | 200 |
| GET | `/courses` | List courses | 200 |
| POST | `/courses` | Create a course | 201 |
| GET | `/students` | List students | 200 |
| POST | `/students` | Create a student | 201 |
| GET | `/students/{number}` | Get one student with GPA | 200 |
| PUT | `/students/{number}` | Update name and/or email | 200 |
| DELETE | `/students/{number}` | Delete a student | 204 |
| POST | `/students/{number}/enrollments` | Enroll in a course | 201 |
| DELETE | `/students/{number}/enrollments/{code}?semester=...` | Drop a course | 204 |
| PUT | `/students/{number}/enrollments/{code}/grade` | Assign a grade | 200 |
| GET | `/students/{number}/transcript` | Transcript as plain text | 200 |

Errors return JSON such as `{"error": "AII102 requires: AII101"}` with status 400 (invalid
input or broken rule), 404 (not found), 405 (wrong method) or 409 (already exists).

Run the server in one terminal and the sample client in another:

```bash
python server.py
python client.py
```

Example requests with curl:

```bash
curl http://127.0.0.1:8000/courses
curl -X POST http://127.0.0.1:8000/students -H "Content-Type: application/json" -d '{"student_number": "1001", "name": "Ada", "email": "ada@example.com"}'
curl -X POST http://127.0.0.1:8000/students/1001/enrollments -H "Content-Type: application/json" -d '{"course": "AII101", "semester": "2026-2027 Fall"}'
curl -X PUT http://127.0.0.1:8000/students/1001/enrollments/AII101/grade -H "Content-Type: application/json" -d '{"semester": "2026-2027 Fall", "grade": "BA"}'
curl http://127.0.0.1:8000/students/1001
```

The API is tested in [tests/test_api.py](tests/test_api.py).

## Student GUI (Tkinter)

A simple desktop interface for the class diagram, built with Python's built-in `tkinter`
library. It uses the same `StudentService` as the API, so all business rules stay the same.

```bash
python gui.py
```

- **Dashboard:** summary cards, a searchable student list with GPA, credits and status, and the
  selected student's profile with enroll, grade, drop and transcript actions.
- **Courses:** list courses with prerequisites and enrolled counts, and add new courses.
- **Transcript:** the selected student's full transcript.
- **Usability:** dropdowns prevent typing mistakes, enrollment status is color-coded, the status
  bar confirms each action or shows the error, and deleting a student asks for confirmation.

The GUI is tested in [tests/test_gui.py](tests/test_gui.py).

## Test Cases

Test cases TC01-TC14 for the `Student` class are documented in [TEST_CASES.md](TEST_CASES.md)
and automated in [tests/test_student_cases.py](tests/test_student_cases.py).

## Run

Requires Python 3.9 or newer. No external packages are needed.

The program lists the 2026-2027 Fall courses without grades. A separate scenario with
fictional grades shows the AII101 to AII102 prerequisite. Credits and capacities are
model values, not official course data.

```bash
python main.py
python -m unittest discover tests
```
