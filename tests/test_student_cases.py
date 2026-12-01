"""Test cases TC01-TC14 for the Student class (Software Testing assignment)."""

import unittest

from student_system import Course, Department, EnrollmentStatus, Person, Student

FALL = "2026-2027 Fall"
SPRING = "2026-2027 Spring"


class StudentTestCases(unittest.TestCase):
    def setUp(self):
        self.department = Department("COM", "Computer Engineering")
        self.student = self.new_student()
        self.aii101 = Course("AII101")
        self.aii102 = Course("AII102", prerequisites=[self.aii101])

    def new_student(self, email="test@example.com"):
        return Student("P1", "Test Student", email, "1001", self.department)

    def test_tc01_create_student(self):
        self.assertIsInstance(self.student, Person)
        self.assertEqual(self.student.get_role(), "Student")
        self.assertIn(self.student, self.department.students)

    def test_tc02_reject_invalid_email(self):
        with self.assertRaisesRegex(ValueError, "email is not valid"):
            self.new_student(email="wrong-email")

    def test_tc03_enroll_in_course(self):
        enrollment = self.student.enroll(self.aii101, FALL)
        self.assertIn(enrollment, self.student.enrollments)
        self.assertIn(enrollment, self.aii101.enrollments)
        self.assertIs(enrollment.status, EnrollmentStatus.ACTIVE)

    def test_tc04_reject_duplicate_enrollment(self):
        self.student.enroll(self.aii101, FALL)
        with self.assertRaisesRegex(ValueError, "already enrolled"):
            self.student.enroll(self.aii101, FALL)
        self.assertEqual(len(self.student.enrollments), 1)

    def test_tc05_reject_missing_prerequisite(self):
        with self.assertRaisesRegex(ValueError, "AII102 requires: AII101"):
            self.student.enroll(self.aii102, FALL)
        self.assertEqual(self.student.enrollments, [])

    def test_tc06_accept_passed_prerequisite(self):
        self.student.enroll(self.aii101, FALL)
        self.student.assign_grade(self.aii101, FALL, "BA")
        self.student.enroll(self.aii102, SPRING)
        self.assertEqual(len(self.student.enrollments), 2)

    def test_tc07_credit_limit_boundary(self):
        self.student.enroll(Course("X30", credits=30), FALL)
        self.assertEqual(self.student.semester_credits(FALL), 30)

    def test_tc08_credit_limit_exceeded(self):
        self.student.enroll(Course("X30", credits=30), FALL)
        with self.assertRaisesRegex(ValueError, "credit limit exceeded"):
            self.student.enroll(Course("X1", credits=1), FALL)

    def test_tc09_reject_full_course(self):
        course = Course("AII101", capacity=1)
        self.new_student().enroll(course, FALL)
        with self.assertRaisesRegex(ValueError, "AII101 is full"):
            self.student.enroll(course, FALL)

    def test_tc10_calculate_gpa(self):
        other = Course("AII201", credits=4)
        self.student.enroll(self.aii101, FALL)
        self.student.enroll(other, FALL)
        self.student.assign_grade(self.aii101, FALL, "AA")
        self.student.assign_grade(other, FALL, "BB")
        self.assertEqual(self.student.calculate_gpa(), 3.43)

    def test_tc11_gpa_without_grades(self):
        self.student.enroll(self.aii101, FALL)
        self.assertIsNone(self.student.calculate_gpa())

    def test_tc12_reject_invalid_grade(self):
        self.student.enroll(self.aii101, FALL)
        with self.assertRaisesRegex(ValueError, "invalid grade: XX"):
            self.student.assign_grade(self.aii101, FALL, "XX")

    def test_tc13_reject_dropping_graded_course(self):
        self.student.enroll(self.aii101, FALL)
        self.student.assign_grade(self.aii101, FALL, "BB")
        with self.assertRaisesRegex(ValueError, "cannot drop graded course"):
            self.student.drop(self.aii101, FALL)
        self.assertEqual(len(self.student.enrollments), 1)

    def test_tc14_drop_ungraded_course(self):
        self.student.enroll(self.aii101, FALL)
        self.student.drop(self.aii101, FALL)
        self.assertEqual(self.student.enrollments, [])
        self.assertEqual(self.aii101.enrollments, [])


if __name__ == "__main__":
    unittest.main()
