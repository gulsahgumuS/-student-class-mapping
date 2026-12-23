"""Tests for the Tkinter GUI. They are skipped when no display is available."""

import tkinter as tk
import unittest

from gui import StudentApp
from student_system.api import create_demo_service

FALL = "2026-2027 Fall"


class StudentGuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("no display available")
        self.root.withdraw()
        self.app = StudentApp(self.root, create_demo_service())
        self.errors = []
        self.app.show_error = lambda title, message: self.errors.append(message)
        self.app.confirm = lambda title, message: True

    def tearDown(self):
        self.root.destroy()

    def add_ada(self):
        self.app.number.set("1001")
        self.app.name.set("Ada")
        self.app.email.set("ada@example.com")
        self.app.add_student()

    def test_add_student_shows_in_list(self):
        self.add_ada()
        self.assertEqual(self.app.students.get_children(), ("1001",))
        self.assertEqual(self.app.selected_number(), "1001")
        self.assertEqual(self.errors, [])

    def test_invalid_email_shows_error(self):
        self.app.number.set("1002")
        self.app.name.set("Bob")
        self.app.email.set("wrong")
        self.app.add_student()
        self.assertEqual(self.errors, ["email is not valid"])
        self.assertEqual(self.app.students.get_children(), ())

    def test_enroll_grade_and_gpa(self):
        self.add_ada()
        self.app.course.set("AII101")
        self.app.semester.set(FALL)
        self.app.enroll()
        self.app.grade.set("BA")
        self.app.assign_grade()
        self.assertEqual(self.errors, [])
        number, name, gpa, credits, status = self.app.students.item("1001", "values")
        self.assertEqual((gpa, credits, status), ("3.50", "3 cr", "Good standing"))

    def test_prerequisite_error(self):
        self.add_ada()
        self.app.course.set("AII102")
        self.app.enroll()
        self.assertEqual(self.errors, ["AII102 requires: AII101"])

    def test_actions_need_selected_student(self):
        self.app.enroll()
        self.assertEqual(self.errors, ["Select a student first."])

    def test_add_course_with_prerequisite(self):
        self.app.new_code.set("AII201")
        self.app.new_title.set("Data Structures")
        self.app.new_prerequisite.set("AII102")
        self.app.add_course()
        self.assertEqual(self.errors, [])
        values = self.app.courses.item(self.app.courses.get_children()[-1], "values")
        self.assertEqual((values[0], values[4]), ("AII201", "AII102"))
        self.assertIn("AII201 | Data Structures", self.app.course_box.cget("values"))

    def test_transcript_page_shows_selected_student(self):
        self.add_ada()
        self.app.open_transcript()
        self.assertEqual(self.app.current_page, "Transcript")
        self.assertIn("Transcript: Ada (1001)", self.app.transcript_text.get("1.0", "end"))

    def test_summary_cards_respond_to_clicks(self):
        self.add_ada()
        self.app.course.set("AII101")
        self.app.enroll()
        self.app.on_kpi_click("enrollments")
        self.assertEqual(self.app.current_page, "Enrollments")
        self.assertEqual(len(self.app.all_enrollments.get_children()), 1)
        self.app.on_kpi_click("courses")
        self.assertEqual(self.app.current_page, "Courses")
        self.app.on_kpi_click("gpa")
        self.assertTrue(self.app.sort_by_gpa)
        self.assertEqual(self.app.current_page, "Overview")

    def test_update_and_delete(self):
        self.add_ada()
        self.app.name.set("Ada Lovelace")
        self.app.update_student()
        self.assertEqual(self.app.students.item("1001", "values")[1], "Ada Lovelace")
        self.app.delete_student()
        self.assertEqual(self.app.students.get_children(), ())


if __name__ == "__main__":
    unittest.main()
