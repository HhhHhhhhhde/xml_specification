"""
Oracle XMLServer for the B-system XML schema.

The service exposes Oracle table data as XML that matches studentB.xsd,
classB.xsd, and choiceB.xsd, and validates inbound XML before writing rows.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from lxml import etree

from utils.xml_transform_util import XmlTransformUtil


BASE_DIR = Path(__file__).resolve().parent
SCHEMA_DIR = BASE_DIR.parent / "schema-spec"


class XmlValidationError(ValueError):
    """Raised when XML content does not match the expected XSD."""


class OracleRepository:
    """Thin database access layer for the Oracle teaching-system tables."""

    def __init__(
        self,
        user: Optional[str] = None,
        password: Optional[str] = None,
        dsn: Optional[str] = None,
    ):
        self.user = user or os.getenv("ORACLE_USER", "system")
        self.password = password or os.getenv("ORACLE_PASSWORD", "")
        self.dsn = dsn or os.getenv("ORACLE_DSN", "localhost:1521/FREEPDB1")

    def _connect(self):
        try:
            import oracledb
        except ImportError as exc:
            raise RuntimeError(
                "python-oracledb is required to connect to Oracle. "
                "Install it with: pip install oracledb"
            ) from exc

        return oracledb.connect(user=self.user, password=self.password, dsn=self.dsn)

    def _fetch_all(self, sql: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        connection = self._connect()
        try:
            cursor = connection.cursor()
            try:
                cursor.execute(sql, params or {})
                columns = [column[0] for column in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            finally:
                cursor.close()
        finally:
            connection.close()

    def list_students(self) -> List[Dict[str, Any]]:
        return self._fetch_all(
            """
            SELECT
              StudentId AS "StudentId",
              StudentName AS "StudentName",
              Gender AS "Gender",
              Major AS "Major",
              Password AS "Password"
            FROM Students
            ORDER BY StudentId
            """
        )

    def list_courses(self, share_only: bool = False) -> List[Dict[str, Any]]:
        sql = """
            SELECT
              CourseId AS "CourseId",
              CourseName AS "CourseName",
              Hours AS "Hours",
              Credit AS "Credit",
              Teacher AS "Teacher",
              Location AS "Location",
              ShareFlag AS "ShareFlag"
            FROM Courses
        """
        params: Dict[str, Any] = {}
        if share_only:
            sql += ' WHERE ShareFlag = :share_flag'
            params["share_flag"] = "1"
        sql += " ORDER BY CourseId"
        return self._fetch_all(sql, params)

    def list_choices(self) -> List[Dict[str, Any]]:
        return self._fetch_all(
            """
            SELECT
              CourseId AS "CourseId",
              StudentId AS "StudentId",
              Grade AS "Grade"
            FROM Choices
            ORDER BY CourseId, StudentId
            """
        )

    def upsert_students(self, students: Iterable[Dict[str, Any]]) -> int:
        rows = list(students)
        if not rows:
            return 0

        sql = """
            MERGE INTO Students target
            USING (
              SELECT
                :StudentId AS StudentId,
                :StudentName AS StudentName,
                :Gender AS Gender,
                :Major AS Major,
                :Password AS Password
              FROM dual
            ) source
            ON (target.StudentId = source.StudentId)
            WHEN MATCHED THEN UPDATE SET
              target.StudentName = source.StudentName,
              target.Gender = source.Gender,
              target.Major = source.Major,
              target.Password = source.Password
            WHEN NOT MATCHED THEN INSERT
              (StudentId, StudentName, Gender, Major, Password)
            VALUES
              (source.StudentId, source.StudentName, source.Gender, source.Major, source.Password)
        """
        return self._execute_many(sql, rows)

    def upsert_choices(self, choices: Iterable[Dict[str, Any]]) -> int:
        rows = list(choices)
        if not rows:
            return 0

        sql = """
            MERGE INTO Choices target
            USING (
              SELECT
                :CourseId AS CourseId,
                :StudentId AS StudentId,
                :Grade AS Grade
              FROM dual
            ) source
            ON (target.CourseId = source.CourseId AND target.StudentId = source.StudentId)
            WHEN MATCHED THEN UPDATE SET
              target.Grade = source.Grade
            WHEN NOT MATCHED THEN INSERT
              (CourseId, StudentId, Grade)
            VALUES
              (source.CourseId, source.StudentId, source.Grade)
        """
        return self._execute_many(sql, rows)

    def _execute_many(self, sql: str, rows: List[Dict[str, Any]]) -> int:
        connection = self._connect()
        try:
            cursor = connection.cursor()
            try:
                cursor.executemany(sql, rows)
                connection.commit()
                return len(rows)
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()
        finally:
            connection.close()


class OracleXmlService:
    """XML conversion and validation logic for the Oracle/B-system server."""

    def __init__(self, repository: OracleRepository, schema_dir: Path = SCHEMA_DIR):
        self.repository = repository
        self.schema_dir = Path(schema_dir)
        self.transform = XmlTransformUtil()

    def export_students_xml(self) -> str:
        return self._create_and_validate_list_xml(
            "Students",
            "Student",
            self.repository.list_students(),
            "studentB.xsd",
        )

    def export_courses_xml(self, share_only: bool = False) -> str:
        return self._create_and_validate_list_xml(
            "Courses",
            "Course",
            self.repository.list_courses(share_only=share_only),
            "classB.xsd",
        )

    def export_choices_xml(self) -> str:
        return self._create_and_validate_list_xml(
            "Choices",
            "Choice",
            self.repository.list_choices(),
            "choiceB.xsd",
        )

    def import_students_xml(self, xml_content: str) -> Dict[str, int]:
        self._validate_xml(xml_content, "studentB.xsd")
        students = self.transform.parse_xml_list(xml_content, "Student")
        return {"imported": self.repository.upsert_students(students)}

    def import_choices_xml(self, xml_content: str) -> Dict[str, int]:
        self._validate_xml(xml_content, "choiceB.xsd")
        choices = self.transform.parse_xml_list(xml_content, "Choice")
        return {"imported": self.repository.upsert_choices(choices)}

    def _create_and_validate_list_xml(
        self,
        root_name: str,
        item_name: str,
        rows: List[Dict[str, Any]],
        xsd_name: str,
    ) -> str:
        xml_content = self.transform.create_xml_from_list(root_name, item_name, rows)
        self._validate_xml(xml_content, xsd_name)
        return xml_content

    def _validate_xml(self, xml_content: str, xsd_name: str) -> None:
        xsd_path = self.schema_dir / xsd_name
        try:
            xsd_doc = etree.parse(str(xsd_path))
            schema = etree.XMLSchema(xsd_doc)
            xml_doc = etree.fromstring(xml_content.encode("utf-8"))
        except etree.XMLSyntaxError as exc:
            raise XmlValidationError(f"XML 解析失败: {exc}") from exc

        if not schema.validate(xml_doc):
            errors = "; ".join(str(error) for error in schema.error_log)
            raise XmlValidationError(f"XML 不符合 {xsd_name}: {errors}")


def create_app(repository: Optional[OracleRepository] = None):
    from flask import Flask, Response, jsonify, request

    app = Flask(__name__)
    service = OracleXmlService(repository or OracleRepository())

    def xml_response(xml_content: str) -> Response:
        return Response(xml_content, status=200, content_type="application/xml; charset=utf-8")

    @app.errorhandler(XmlValidationError)
    def handle_xml_validation_error(error):
        return jsonify({"success": False, "error": str(error)}), 400

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        return jsonify({"success": False, "error": str(error)}), 500

    @app.get("/health")
    def health():
        return jsonify({"success": True, "service": "oracle-xml-server", "system": "B"})

    @app.get("/xml/students")
    def get_students():
        return xml_response(service.export_students_xml())

    @app.post("/xml/students")
    def post_students():
        result = service.import_students_xml(request.get_data(as_text=True))
        return jsonify({"success": True, **result})

    @app.get("/xml/courses")
    def get_courses():
        share_value = request.args.get("share", "").lower()
        share_only = share_value in {"1", "true", "yes", "y"}
        return xml_response(service.export_courses_xml(share_only=share_only))

    @app.get("/xml/choices")
    def get_choices():
        return xml_response(service.export_choices_xml())

    @app.post("/xml/choices")
    def post_choices():
        result = service.import_choices_xml(request.get_data(as_text=True))
        return jsonify({"success": True, **result})

    return app


if __name__ == "__main__":
    host = os.getenv("ORACLE_XML_HOST", "0.0.0.0")
    port = int(os.getenv("ORACLE_XML_PORT", "5003"))
    debug = os.getenv("ORACLE_XML_DEBUG", "0") in {"1", "true", "yes"}
    create_app().run(host=host, port=port, debug=debug)
