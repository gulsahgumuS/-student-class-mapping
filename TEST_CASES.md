# Test Cases for the Student Implementation Class

**Course:** AII003 | Software Engineering | Priscilla Olawale

**Student:** Gülşah Gümüş | 20221903

**Class under test:** `Student` ([student_system/student.py](student_system/student.py))

**Automated tests:** [tests/test_student_cases.py](tests/test_student_cases.py)

## Purpose and method

These test cases check object creation, enrollment rules, grading, GPA calculation, and
dropping courses. They cover normal, invalid, and boundary inputs. Each case starts with a
new student and department. Courses have 3 credits and a capacity of 30 unless stated
otherwise.

## Test cases

| ID | Test | Input / steps | Expected result | Actual result | Status |
| --- | --- | --- | --- | --- | --- |
| TC01 | Create a student | Valid name, e-mail, number, department | Object is a Person, role is "Student", listed in department | is Person = True, role = Student, in department = True | Pass |
| TC02 | Reject invalid e-mail | e-mail = "wrong-email" | ValueError | ValueError: email is not valid | Pass |
| TC03 | Enroll in a course | enroll(AII101, Fall) | Enrollment stored in student and course, status Active | In student = True, in course = True, status = Active | Pass |
| TC04 | Reject duplicate enrollment | enroll(AII101, Fall) twice | ValueError, still 1 enrollment | ValueError: already enrolled in or passed AII101; count = 1 | Pass |
| TC05 | Reject missing prerequisite | enroll(AII102) without passing AII101 | ValueError, no enrollment | ValueError: AII102 requires: AII101; count = 0 | Pass |
| TC06 | Accept passed prerequisite | AII101 = BA, then enroll(AII102, Spring) | 2 enrollments | count = 2 | Pass |
| TC07 | Credit limit boundary (30) | One course with 30 credits | Accepted, 30 credits | credits = 30 | Pass |
| TC08 | Credit limit exceeded (31) | 30 credits, then a 1-credit course | ValueError | ValueError: credit limit exceeded for 2026-2027 Fall | Pass |
| TC09 | Reject full course | Capacity 1, already has 1 student | ValueError | ValueError: AII101 is full for 2026-2027 Fall | Pass |
| TC10 | Calculate GPA | AA (3 cr) and BB (4 cr) | (4.0\*3 + 3.0\*4) / 7 = 3.43 | GPA = 3.43 | Pass |
| TC11 | GPA without grades | One course, no grade | None | GPA = None | Pass |
| TC12 | Reject invalid grade | assign_grade(AII101, Fall, "XX") | ValueError | ValueError: invalid grade: XX | Pass |
| TC13 | Reject dropping a graded course | AII101 = BB, then drop(AII101) | ValueError, enrollment kept | ValueError: cannot drop graded course AII101; count = 1 | Pass |
| TC14 | Drop an ungraded course | enroll(AII101), then drop(AII101) | Removed from student and course | student = 0, course = 0 | Pass |

## Result

14 test cases were executed on 1 December 2026 with Python 3.12.2. All 14 passed.

## Run

```bash
python -m unittest discover -v tests
```
