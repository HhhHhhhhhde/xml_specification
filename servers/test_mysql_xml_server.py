import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mysql_xml_server import MysqlXmlService, XmlValidationError


class FakeMysqlRepository:
    def __init__(self):
        self.students = [
            {
                "Sno": "C2024001",
                "Snm": "ZhangSan",
                "Sex": "M",
                "Sde": "CS",
                "Pwd": "123",
            }
        ]
        self.courses = [
            {
                "Cno": "C001",
                "Cnm": "Database",
                "Ctm": "48",
                "Cpt": "3",
                "Tec": "Wang",
                "Pla": "Room101",
                "Share": "1",
            }
        ]
        self.choices = [
            {"Cno": "C001", "Sno": "C2024001", "Grd": "0"}
        ]
        self.saved_choices = []

    def list_students(self):
        return self.students

    def list_courses(self, share_only=False):
        if share_only:
            return [course for course in self.courses if course["Share"] == "1"]
        return self.courses

    def list_choices(self):
        return self.choices

    def upsert_choices(self, choices):
        self.saved_choices.extend(choices)
        return len(choices)

    def upsert_students(self, students):
        pass


class TestMysqlXmlService(unittest.TestCase):
    def setUp(self):
        self.repo = FakeMysqlRepository()
        self.service = MysqlXmlService(self.repo)

    def test_exports_students_as_c_system_xml(self):
        xml_content = self.service.export_students_xml()

        self.assertIn("<Students>", xml_content)
        self.assertIn("<Sno>C2024001</Sno>", xml_content)
        self.assertIn("<Pwd>123</Pwd>", xml_content)

    def test_exports_shared_courses_as_c_system_xml(self):
        xml_content = self.service.export_courses_xml(share_only=True)

        self.assertIn("<Courses>", xml_content)
        self.assertIn("<Cno>C001</Cno>", xml_content)
        self.assertIn("<Share>1</Share>", xml_content)

    def test_exports_choices_as_c_system_xml(self):
        xml_content = self.service.export_choices_xml()

        self.assertIn("<Choices>", xml_content)
        self.assertIn("<Sno>C2024001</Sno>", xml_content)
        self.assertIn("<Grd>0</Grd>", xml_content)

    def test_import_choices_validates_and_saves_rows(self):
        xml_content = """<?xml version="1.0" ?>
<Choices>
  <Choice>
    <Cno>C001</Cno>
    <Sno>A2024001</Sno>
    <Grd>95</Grd>
  </Choice>
</Choices>"""

        result = self.service.import_choices_xml(xml_content)

        self.assertEqual(result, {"imported": 1})
        self.assertEqual(
            self.repo.saved_choices,
            [{"Cno": "C001", "Sno": "A2024001", "Grd": "95"}],
        )

    def test_import_choices_rejects_xml_that_does_not_match_choice_schema(self):
        # Missing Grd node -> should fail validation according to choiceC.xsd
        xml_content = """<?xml version="1.0" ?>
<Choices>
  <Choice>
    <Cno>C001</Cno>
    <Sno>A2024001</Sno>
  </Choice>
</Choices>"""

        with self.assertRaises(XmlValidationError):
            self.service.import_choices_xml(xml_content)

        self.assertEqual(self.repo.saved_choices, [])


if __name__ == "__main__":
    unittest.main()