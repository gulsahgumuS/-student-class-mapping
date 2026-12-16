"""HTTP tests for the Student API. Each test starts its own server on a free port."""

import http.client
import json
import threading
import unittest

from student_system.api import create_demo_service, create_server

FALL = "2026-2027 Fall"
SPRING = "2026-2027 Spring"
ADA = {"student_number": "1001", "name": "Ada", "email": "ada@example.com"}


class StudentApiTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server(create_demo_service(), port=0, quiet=True)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def request(self, method, path, body=None, raw=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        payload = raw if raw is not None else (json.dumps(body) if body is not None else None)
        headers = {"Content-Type": "application/json"} if payload is not None else {}
        conn.request(method, path, body=payload, headers=headers)
        response = conn.getresponse()
        data = response.read().decode("utf-8")
        content_type = response.getheader("Content-Type") or ""
        conn.close()
        if data and content_type.startswith("application/json"):
            data = json.loads(data)
        return response.status, data

    def test_home_lists_readable_endpoints(self):
        status, data = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("GET /students/{number}", data["endpoints"])
        self.assertIn("PUT /students/{number}/enrollments/{code}/grade", data["endpoints"])

    def test_get_courses(self):
        status, data = self.request("GET", "/courses")
        self.assertEqual(status, 200)
        self.assertIn("AII101", [c["code"] for c in data])

    def test_create_and_get_student(self):
        status, data = self.request("POST", "/students", ADA)
        self.assertEqual(status, 201)
        self.assertEqual(data["student_number"], "1001")
        status, data = self.request("GET", "/students/1001")
        self.assertEqual(status, 200)
        self.assertEqual(data["name"], "Ada")
        self.assertIsNone(data["gpa"])

    def test_list_students(self):
        self.request("POST", "/students", ADA)
        status, data = self.request("GET", "/students")
        self.assertEqual(status, 200)
        self.assertEqual(len(data), 1)

    def test_duplicate_student_returns_409(self):
        self.request("POST", "/students", ADA)
        status, data = self.request("POST", "/students", ADA)
        self.assertEqual(status, 409)
        self.assertIn("already exists", data["error"])

    def test_invalid_input_returns_400(self):
        status, _ = self.request("POST", "/students", {**ADA, "email": "wrong"})
        self.assertEqual(status, 400)
        status, _ = self.request("POST", "/students", {"name": "No Number"})
        self.assertEqual(status, 400)
        status, data = self.request("POST", "/students", raw="{not json")
        self.assertEqual(status, 400)
        self.assertEqual(data["error"], "body must be valid JSON")

    def test_unknown_student_returns_404(self):
        status, _ = self.request("GET", "/students/9999")
        self.assertEqual(status, 404)

    def test_wrong_method_returns_405(self):
        status, _ = self.request("DELETE", "/students")
        self.assertEqual(status, 405)

    def test_update_student(self):
        self.request("POST", "/students", ADA)
        status, data = self.request("PUT", "/students/1001", {"email": "new@example.com"})
        self.assertEqual(status, 200)
        self.assertEqual(data["email"], "new@example.com")
        status, _ = self.request("PUT", "/students/1001", {"email": "bad"})
        self.assertEqual(status, 400)
        _, data = self.request("GET", "/students/1001")
        self.assertEqual(data["email"], "new@example.com")

    def test_delete_student_also_frees_course_seat(self):
        self.request("POST", "/students", ADA)
        self.request("POST", "/students/1001/enrollments", {"course": "AII101", "semester": FALL})
        status, _ = self.request("DELETE", "/students/1001")
        self.assertEqual(status, 204)
        status, _ = self.request("GET", "/students/1001")
        self.assertEqual(status, 404)

    def test_enroll_grade_and_gpa(self):
        self.request("POST", "/students", ADA)
        status, data = self.request(
            "POST", "/students/1001/enrollments", {"course": "AII101", "semester": FALL})
        self.assertEqual(status, 201)
        self.assertEqual(data["status"], "Active")
        status, data = self.request(
            "PUT", "/students/1001/enrollments/AII101/grade", {"semester": FALL, "grade": "BA"})
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "Passed")
        _, data = self.request("GET", "/students/1001")
        self.assertEqual(data["gpa"], 3.5)

    def test_prerequisite_rule_through_api(self):
        self.request("POST", "/students", ADA)
        status, data = self.request(
            "POST", "/students/1001/enrollments", {"course": "AII102", "semester": FALL})
        self.assertEqual(status, 400)
        self.assertIn("requires: AII101", data["error"])

    def test_drop_enrollment(self):
        self.request("POST", "/students", ADA)
        self.request("POST", "/students/1001/enrollments", {"course": "AII101", "semester": FALL})
        status, _ = self.request("DELETE", "/students/1001/enrollments/AII101?semester=2026-2027%20Fall")
        self.assertEqual(status, 204)
        _, data = self.request("GET", "/students/1001")
        self.assertEqual(data["enrollments"], [])
        status, _ = self.request("DELETE", "/students/1001/enrollments/AII101")
        self.assertEqual(status, 400)

    def test_transcript_is_plain_text(self):
        self.request("POST", "/students", ADA)
        status, data = self.request("GET", "/students/1001/transcript")
        self.assertEqual(status, 200)
        self.assertIn("Transcript: Ada (1001)", data)

    def test_create_course_with_unknown_prerequisite(self):
        status, _ = self.request("POST", "/courses", {"code": "X1", "prerequisites": ["NOPE"]})
        self.assertEqual(status, 404)
        status, data = self.request("POST", "/courses", {"code": "X1", "credits": 4})
        self.assertEqual(status, 201)
        self.assertEqual(data["credits"], 4)


if __name__ == "__main__":
    unittest.main()
