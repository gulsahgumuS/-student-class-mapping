"""Simple HTTP API for the Student class, using only the Python standard library."""

from __future__ import annotations

import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, urlparse

from .course import Course
from .department import Department
from .enrollment import Enrollment
from .student import Student


class ApiError(Exception):
    def __init__(self, status: HTTPStatus, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


class StudentService:
    def __init__(self, department: Department) -> None:
        self.department = department
        self._next_person_id = 1

    def find_course(self, code: str) -> Course:
        for course in self.department.courses:
            if course.code == code:
                return course
        raise ApiError(HTTPStatus.NOT_FOUND, f"course {code} not found")

    def find_student(self, number: str) -> Student:
        for student in self.department.students:
            if student.student_number == number:
                return student
        raise ApiError(HTTPStatus.NOT_FOUND, f"student {number} not found")

    def create_course(self, data: dict) -> Course:
        code = _required(data, "code")
        if any(c.code == code for c in self.department.courses):
            raise ApiError(HTTPStatus.CONFLICT, f"course {code} already exists")
        prerequisites = [self.find_course(c) for c in data.get("prerequisites", [])]
        course = Course(
            code,
            data.get("title", ""),
            int(data.get("credits", 3)),
            int(data.get("capacity", 30)),
            prerequisites,
        )
        self.department.add_course(course)
        return course

    def create_student(self, data: dict) -> Student:
        number = _required(data, "student_number")
        if any(s.student_number == number for s in self.department.students):
            raise ApiError(HTTPStatus.CONFLICT, f"student {number} already exists")
        person_id = f"P{self._next_person_id:03d}"
        student = Student(
            person_id, _required(data, "name"), _required(data, "email"), number, self.department
        )
        self._next_person_id += 1
        return student

    def update_student(self, number: str, data: dict) -> Student:
        student = self.find_student(number)
        student.update_contact(name=data.get("name"), email=data.get("email"))
        return student

    def delete_student(self, number: str) -> None:
        student = self.find_student(number)
        for enrollment in list(student.enrollments):
            enrollment.course.enrollments.remove(enrollment)
        self.department.students.remove(student)

    def enroll(self, number: str, data: dict) -> Enrollment:
        student = self.find_student(number)
        course = self.find_course(_required(data, "course"))
        return student.enroll(course, _required(data, "semester"))

    def drop(self, number: str, code: str, semester: str) -> None:
        self.find_student(number).drop(self.find_course(code), semester)

    def assign_grade(self, number: str, code: str, data: dict) -> Enrollment:
        student = self.find_student(number)
        course = self.find_course(code)
        semester = _required(data, "semester")
        student.assign_grade(course, semester, _required(data, "grade"))
        return student._require(course, semester)


def _required(data: dict, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ApiError(HTTPStatus.BAD_REQUEST, f"'{field}' is required")
    return value


def course_to_dict(course: Course) -> dict:
    return {
        "code": course.code,
        "title": course.title,
        "credits": course.credits,
        "capacity": course.capacity,
        "prerequisites": [p.code for p in course.prerequisites],
    }


def enrollment_to_dict(enrollment: Enrollment) -> dict:
    return {
        "course": enrollment.course.code,
        "semester": enrollment.semester,
        "grade": enrollment.grade.name if enrollment.grade else None,
        "status": enrollment.status.value,
    }


def student_to_dict(student: Student) -> dict:
    return {
        "student_number": student.student_number,
        "name": student.name,
        "email": student.email,
        "department": student.department.name,
        "enrollments": [enrollment_to_dict(e) for e in student.enrollments],
        "gpa": student.calculate_gpa(),
        "earned_credits": student.earned_credits(),
    }


Route =tuple[str, re.Pattern, Callable[..., tuple[HTTPStatus, Any]]]

ROUTES: list[Route] = [
    ("GET", re.compile(r"/"), lambda s, m, b, q: (HTTPStatus.OK, {
        "service": "Student API",
        "endpoints": [f"{method} {_readable(pattern)}" for method, pattern, _ in ROUTES],
    })),
    ("GET", re.compile(r"/courses"), lambda s, m, b, q: (
        HTTPStatus.OK, [course_to_dict(c) for c in s.department.courses])),
    ("POST", re.compile(r"/courses"), lambda s, m, b, q: (
        HTTPStatus.CREATED, course_to_dict(s.create_course(b)))),
    ("GET", re.compile(r"/students"), lambda s, m, b, q: (
        HTTPStatus.OK, [student_to_dict(st) for st in s.department.students])),
    ("POST", re.compile(r"/students"), lambda s, m, b, q: (
        HTTPStatus.CREATED, student_to_dict(s.create_student(b)))),
    ("GET", re.compile(r"/students/(?P<number>[^/]+)"), lambda s, m, b, q: (
        HTTPStatus.OK, student_to_dict(s.find_student(m["number"])))),
    ("PUT", re.compile(r"/students/(?P<number>[^/]+)"), lambda s, m, b, q: (
        HTTPStatus.OK, student_to_dict(s.update_student(m["number"], b)))),
    ("DELETE", re.compile(r"/students/(?P<number>[^/]+)"), lambda s, m, b, q: (
        s.delete_student(m["number"]), (HTTPStatus.NO_CONTENT, None))[1]),
    ("POST", re.compile(r"/students/(?P<number>[^/]+)/enrollments"), lambda s, m, b, q: (
        HTTPStatus.CREATED, enrollment_to_dict(s.enroll(m["number"], b)))),
    ("DELETE", re.compile(r"/students/(?P<number>[^/]+)/enrollments/(?P<code>[^/]+)"),
     lambda s, m, b, q: (
        s.drop(m["number"], m["code"], _query_value(q, "semester")),
        (HTTPStatus.NO_CONTENT, None))[1]),
    ("PUT", re.compile(r"/students/(?P<number>[^/]+)/enrollments/(?P<code>[^/]+)/grade"),
     lambda s, m, b, q: (
        HTTPStatus.OK, enrollment_to_dict(s.assign_grade(m["number"], m["code"], b)))),
    ("GET", re.compile(r"/students/(?P<number>[^/]+)/transcript"), lambda s, m, b, q: (
        HTTPStatus.OK, s.find_student(m["number"]).transcript().render())),
]


def _readable(pattern: re.Pattern) -> str:
    return re.sub(r"\(\?P<(\w+)>\[\^/\]\+\)", r"{\1}", pattern.pattern)


def _query_value(query: dict, name: str) -> str:
    values = query.get(name)
    if not values or not values[0].strip():
        raise ApiError(HTTPStatus.BAD_REQUEST, f"query parameter '{name}' is required")
    return values[0]


def make_handler(service: StudentService, quiet: bool = False) -> type[BaseHTTPRequestHandler]:
    class StudentApiHandler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        def do_PUT(self) -> None:
            self._dispatch("PUT")

        def do_DELETE(self) -> None:
            self._dispatch("DELETE")

        def log_message(self, format: str, *args: Any) -> None:
            if not quiet:
                super().log_message(format, *args)

        def _dispatch(self, method: str) -> None:
            url = urlparse(self.path)
            path = url.path.rstrip("/") or "/"
            matched_path = False
            try:
                for route_method, pattern, action in ROUTES:
                    match = pattern.fullmatch(path)
                    if not match:
                        continue
                    matched_path = True
                    if route_method == method:
                        body = self._read_json() if method in ("POST", "PUT") else {}
                        status, payload = action(service, match, body, parse_qs(url.query))
                        self._send(status, payload)
                        return
                if matched_path:
                    raise ApiError(HTTPStatus.METHOD_NOT_ALLOWED, f"{method} is not allowed here")
                raise ApiError(HTTPStatus.NOT_FOUND, f"{path} not found")
            except ApiError as error:
                self._send(error.status, {"error": error.message})
            except ValueError as error:
                self._send(HTTPStatus.BAD_REQUEST, {"error": str(error)})

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ApiError(HTTPStatus.BAD_REQUEST, "body must be valid JSON") from None
            if not isinstance(data, dict):
                raise ApiError(HTTPStatus.BAD_REQUEST, "body must be a JSON object")
            return data

        def _send(self, status: HTTPStatus, payload: Any) -> None:
            if payload is None:
                self.send_response(status)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if isinstance(payload, str):
                body, content_type = payload.encode("utf-8"), "text/plain; charset=utf-8"
            else:
                body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
                content_type = "application/json; charset=utf-8"
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return StudentApiHandler


def create_server(
    service: StudentService, host: str = "127.0.0.1", port: int = 8000, quiet: bool = False
) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(service, quiet))


def create_demo_service(department: Optional[Department] = None) -> StudentService:
    service = StudentService(department or Department("COM", "Computer Engineering"))
    service.create_course({"code": "AII101", "credits": 3})
    service.create_course({"code": "AII102", "credits": 3, "prerequisites": ["AII101"]})
    service.create_course({"code": "AII003", "title": "Software Engineering", "credits": 3})
    return service
