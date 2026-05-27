"""
MySQL XMLServer for the C-system XML schema.

The service exposes MySQL table data as XML that matches studentC.xsd,
classC.xsd, and choiceC.xsd, and validates inbound XML before writing rows.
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


class MysqlRepository:
    """Thin database access layer for the MySQL teaching-system tables (System C)."""

    def __init__(
        self,
        host: Optional[str] = None,
        port: Optional[int] = None,
        user: Optional[str] = None,
        password: Optional[str] = None,
        database: Optional[str] = None,
    ):
        self.host = host or os.getenv("MYSQL_HOST", "127.0.0.1")
        self.port = port or int(os.getenv("MYSQL_PORT", 3306))
        self.user = user or os.getenv("MYSQL_USER", "root")
        self.password = password or os.getenv("MYSQL_PASSWORD", "")
        self.database = database or os.getenv("MYSQL_DATABASE", "db_dept_c")

    def _connect(self):
        try:
            import pymysql
            import pymysql.cursors
        except ImportError as exc:
            raise RuntimeError(
                "PyMySQL is required to connect to MySQL. "
                "Install it with: pip install PyMySQL"
            ) from exc

        return pymysql.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    def _fetch_all(self, sql: str, params: Optional[tuple | dict] = None) -> List[Dict[str, Any]]:
        connection = self._connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql, params or ())
                return cursor.fetchall()
        finally:
            connection.close()

    def list_students(self) -> List[Dict[str, Any]]:
        # Alias must strictly match studentC.xsd tags
        return self._fetch_all(
            """
            SELECT
              Sno AS "Sno",
              Snm AS "Snm",
              Sex AS "Sex",
              Sde AS "Sde",
              Pwd AS "Pwd"
            FROM Student
            ORDER BY Sno
            """
        )

    def list_courses(self, share_only: bool = False) -> List[Dict[str, Any]]:
        # Alias must strictly match classC.xsd tags
        sql = """
            SELECT
              Cno AS "Cno",
              Cnm AS "Cnm",
              Ctm AS "Ctm",
              Cpt AS "Cpt",
              Tec AS "Tec",
              Pla AS "Pla",
              Share AS "Share"
            FROM Course
        """
        params = {}
        if share_only:
            sql += ' WHERE Share = %(share_flag)s'
            params["share_flag"] = "1"
        sql += " ORDER BY Cno"
        return self._fetch_all(sql, params)

    def list_choices(self) -> List[Dict[str, Any]]:
        # Alias must strictly match choiceC.xsd tags
        return self._fetch_all(
            """
            SELECT
              Cno AS "Cno",
              Sno AS "Sno",
              Grd AS "Grd"
            FROM Choice
            ORDER BY Cno, Sno
            """
        )

    def upsert_students(self, students: Iterable[Dict[str, Any]]) -> int:
        rows = list(students)
        if not rows:
            return 0

        # MySQL syntax for UPSERT
        sql = """
            INSERT INTO Student (Sno, Snm, Sex, Sde, Pwd)
            VALUES (%(Sno)s, %(Snm)s, %(Sex)s, %(Sde)s, %(Pwd)s)
            ON DUPLICATE KEY UPDATE 
                Snm = VALUES(Snm),
                Sex = VALUES(Sex),
                Sde = VALUES(Sde),
                Pwd = VALUES(Pwd)
        """
        return self._execute_many(sql, rows)

    def upsert_choices(self, choices: Iterable[Dict[str, Any]]) -> int:
        rows = list(choices)
        if not rows:
            return 0

        sql = """
            INSERT INTO Choice (Cno, Sno, Grd)
            VALUES (%(Cno)s, %(Sno)s, %(Grd)s)
            ON DUPLICATE KEY UPDATE 
                Grd = VALUES(Grd)
        """
        return self._execute_many(sql, rows)

    def _execute_many(self, sql: str, rows: List[Dict[str, Any]]) -> int:
        connection = self._connect()
        try:
            with connection.cursor() as cursor:
                cursor.executemany(sql, rows)
            connection.commit()
            return len(rows)
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


class MysqlXmlService:
    """XML conversion and validation logic for the MySQL/C-system server."""

    def __init__(self, repository: MysqlRepository, schema_dir: Path = SCHEMA_DIR):
        self.repository = repository
        self.schema_dir = Path(schema_dir)
        self.transform = XmlTransformUtil()

    def export_students_xml(self) -> str:
        return self._create_and_validate_list_xml(
            "Students",
            "Student",
            self.repository.list_students(),
            "studentC.xsd",
        )

    def export_courses_xml(self, share_only: bool = False) -> str:
        return self._create_and_validate_list_xml(
            "Courses",
            "Course",
            self.repository.list_courses(share_only=share_only),
            "classC.xsd",
        )

    def export_choices_xml(self) -> str:
        return self._create_and_validate_list_xml(
            "Choices",
            "Choice",
            self.repository.list_choices(),
            "choiceC.xsd",
        )

    def import_students_xml(self, xml_content: str) -> Dict[str, int]:
        self._validate_xml(xml_content, "studentC.xsd")
        students = self.transform.parse_xml_list(xml_content, "Student")
        return {"imported": self.repository.upsert_students(students)}

    def import_choices_xml(self, xml_content: str) -> Dict[str, int]:
        self._validate_xml(xml_content, "choiceC.xsd")
        choices = self.transform.parse_xml_list(xml_content, "Choice")
        return {"imported": self.repository.upsert_choices(choices)}

    def _create_and_validate_list_xml(
        self,
        root_name: str,
        item_name: str,
        rows: List[Dict[str, Any]],
        xsd_name: str,
    ) -> str:
        # Convert integers to string so XML creation handles them cleanly
        cleaned_rows = [{k: str(v) for k, v in row.items()} for row in rows]
        xml_content = self.transform.create_xml_from_list(root_name, item_name, cleaned_rows)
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


def create_app(repository: Optional[MysqlRepository] = None):
    from flask import Flask, Response, jsonify, request

    app = Flask(__name__)
    service = MysqlXmlService(repository or MysqlRepository())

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
        return jsonify({"success": True, "service": "mysql-xml-server", "system": "C"})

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
    host = os.getenv("MYSQL_XML_HOST", "0.0.0.0")
    # 为 C 服务器分配 5004 端口 (避开 B 服务器的 5003)
    port = int(os.getenv("MYSQL_XML_PORT", "5004"))
    debug = os.getenv("MYSQL_XML_DEBUG", "0") in {"1", "true", "yes"}
    create_app().run(host=host, port=port, debug=debug)