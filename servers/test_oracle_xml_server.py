import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oracle_xml_server import OracleXmlService, XmlValidationError


class FakeOracleRepository:
    def __init__(self):
        self.students = [
            {
                "StudentId": "202400001",
                "StudentName": "ZhangSan",
                "Gender": "M",
                "Major": "CS",
                "Password": "123456",
            }
        ]
        self.courses = [
            {
                "CourseId": "B001",
                "CourseName": "Database",
                "Hours": "48",
                "Credit": "3",
                "Teacher": "Li",
                "Location": "Room201",
                "ShareFlag": "1",
            }
        ]
        self.choices = [
            {"CourseId": "B001", "StudentId": "202400001", "Grade": "0"}
        ]
        self.saved_choices = []

    def list_students(self):
        return self.students

    def list_courses(self, share_only=False):
        if share_only:
            return [course for course in self.courses if course["ShareFlag"] == "1"]
        return self.courses

    def list_choices(self):
        return self.choices

    def upsert_choices(self, choices):
        self.saved_choices.extend(choices)
        return len(choices)


class TestOracleXmlService(unittest.TestCase):
    def setUp(self):
        self.repo = FakeOracleRepository()
        self.service = OracleXmlService(self.repo)

    def test_exports_students_as_b_system_xml(self):
        xml_content = self.service.export_students_xml()

        self.assertIn("<Students>", xml_content)
        self.assertIn("<StudentId>202400001</StudentId>", xml_content)
        self.assertIn("<Password>123456</Password>", xml_content)

    def test_exports_shared_courses_as_b_system_xml(self):
        xml_content = self.service.export_courses_xml(share_only=True)

        self.assertIn("<Courses>", xml_content)
        self.assertIn("<CourseId>B001</CourseId>", xml_content)
        self.assertIn("<ShareFlag>1</ShareFlag>", xml_content)

    def test_exports_choices_as_b_system_xml(self):
        xml_content = self.service.export_choices_xml()

        self.assertIn("<Choices>", xml_content)
        self.assertIn("<StudentId>202400001</StudentId>", xml_content)
        self.assertIn("<Grade>0</Grade>", xml_content)

    def test_import_choices_validates_and_saves_rows(self):
        xml_content = """<?xml version="1.0" ?>
<Choices>
  <Choice>
    <CourseId>B001</CourseId>
    <StudentId>202400001</StudentId>
    <Grade>92</Grade>
  </Choice>
</Choices>"""

        result = self.service.import_choices_xml(xml_content)

        self.assertEqual(result, {"imported": 1})
        self.assertEqual(
            self.repo.saved_choices,
            [{"CourseId": "B001", "StudentId": "202400001", "Grade": "92"}],
        )

    def test_import_choices_rejects_xml_that_does_not_match_choice_schema(self):
        xml_content = """<?xml version="1.0" ?>
<Choices>
  <Choice>
    <CourseId>B001</CourseId>
    <StudentId>202400001</StudentId>
  </Choice>
</Choices>"""

        with self.assertRaises(XmlValidationError):
            self.service.import_choices_xml(xml_content)

        self.assertEqual(self.repo.saved_choices, [])


if __name__ == "__main__":
    unittest.main()
