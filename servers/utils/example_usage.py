"""
XML 工具使用示例
演示如何使用 XsdValidatorUtil 和 XmlTransformUtil
"""

import sys
sys.path.insert(0, '.')

from utils.xsd_validator_util import XsdValidatorUtil
from utils.xml_transform_util import XmlTransformUtil


def example_xsd_validation():
    """XSD 验证示例"""
    print("=" * 60)
    print("XSD 验证示例")
    print("=" * 60)
    
    validator = XsdValidatorUtil()
    
    # 示例 1: 验证 XML 文件
    xml_file = "../sample_students_A.xml"
    xsd_file = "../schema-spec/studentA.xsd"
    
    success, message = validator.validate_xml_with_xsd(xml_file, xsd_file)
    print(f"验证结果: {'通过' if success else '失败'}")
    print(f"信息: {message}\n")
    
    # 示例 2: 验证 XML 字符串
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
    <Gender>男</Gender>
    <Department>计算机学院</Department>
    <AccountName>zhangsan001</AccountName>
  </Student>
</Students>"""
    
    success, message = validator.validate_xml_string(xml_content, "")
    print(f"字符串验证结果: {'通过' if success else '失败'}")
    print(f"信息: {message}\n")


def example_xml_parsing():
    """XML 解析示例"""
    print("=" * 60)
    print("XML 解析示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # 示例: 解析 XML 字符串为字典
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
    <Gender>男</Gender>
    <Department>计算机学院</Department>
  </Student>
</Students>"""
    
    data = transform.parse_xml_to_dict(xml_content)
    print("解析结果:")
    print(data)
    print()


def example_xml_creation():
    """XML 创建示例"""
    print("=" * 60)
    print("XML 创建示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # 示例 1: 从字典创建 XML
    student_dict = {
        'StudentId': 'A001',
        'StudentName': '张三',
        'Gender': '男',
        'Department': '计算机学院'
    }
    
    xml_content = transform.create_xml_from_dict('Student', student_dict)
    print("从字典创建的 XML:")
    print(xml_content)
    print()
    
    # 示例 2: 从列表创建 XML
    students = [
        {'StudentId': 'A001', 'StudentName': '张三'},
        {'StudentId': 'A002', 'StudentName': '李四'}
    ]
    
    xml_content = transform.create_xml_from_list('Students', 'Student', students)
    print("从列表创建的 XML:")
    print(xml_content)
    print()


def example_field_mapping():
    """字段映射示例"""
    print("=" * 60)
    print("学生数据映射示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # 示例: A 系统学生数据映射到统一格式
    student_a = {
        'StudentId': 'A001',
        'StudentName': '张三',
        'Gender': '男',
        'Department': '计算机学院'
    }
    
    student_unified = transform.map_student_data(student_a, 'A', 'unified')
    print("A 系学生数据:")
    print(student_a)
    print()
    print("映射到统一格式:")
    print(student_unified)
    print()
    
    # 示例: C 系统学生数据映射到统一格式
    student_c = {
        'Sno': 'C001',
        'Snm': '李小明',
        'Sex': '男',
        'Sde': '管理学院'
    }
    
    student_unified = transform.map_student_data(student_c, 'C', 'unified')
    print("C 系学生数据:")
    print(student_c)
    print()
    print("映射到统一格式:")
    print(student_unified)
    print()


def example_course_mapping():
    """课程数据映射示例"""
    print("=" * 60)
    print("课程数据映射示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # 示例 1: A 系课程映射到统一格式
    course_a = {
        'CourseId': 'A001',
        'CourseName': '数据结构',
        'Credit': '3',
        'Teacher': '李教授',
        'Location': '教学楼A301'
    }
    
    course_unified = transform.map_course_data(course_a, 'A', 'unified')
    print("A 系课程数据:")
    print(course_a)
    print()
    print("映射到统一格式:")
    print(course_unified)
    print()
    
    # 示例 2: C 系课程映射到统一格式
    course_c = {
        'Cno': 'C001',
        'Cnm': '管理学原理',
        'Cpt': '3',
        'Tec': '陈一教授',
        'Pla': '管理楼C201'
    }
    
    course_unified = transform.map_course_data(course_c, 'C', 'unified')
    print("C 系课程数据:")
    print(course_c)
    print()
    print("映射到统一格式:")
    print(course_unified)
    print()


def example_choice_mapping():
    """选课数据映射示例"""
    print("=" * 60)
    print("选课数据映射示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # 示例: A 系选课数据映射到统一格式
    choice_a = {
        'CourseId': 'A001',
        'StudentId': 'A001',
        'Grade': '85'
    }
    
    choice_unified = transform.map_choice_data(choice_a, 'A', 'unified')
    print("A 系选课数据:")
    print(choice_a)
    print()
    print("映射到统一格式:")
    print(choice_unified)
    print()


def example_xml_conversion():
    """XML 和 JSON 转换示例"""
    print("=" * 60)
    print("XML 和 JSON 转换示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    # XML 转 JSON
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Student>
  <StudentId>A001</StudentId>
  <StudentName>张三</StudentName>
  <Gender>男</Gender>
</Student>"""
    
    json_content = transform.xml_to_json(xml_content)
    print("XML 转 JSON:")
    print(json_content)
    print()
    
    # JSON 转 XML
    json_str = '{"StudentId": "A002", "StudentName": "李四", "Gender": "女"}'
    xml_output = transform.json_to_xml(json_str, 'Student')
    print("JSON 转 XML:")
    print(xml_output)
    print()


def example_xml_modification():
    """XML 修改示例"""
    print("=" * 60)
    print("XML 修改示例")
    print("=" * 60)
    
    transform = XmlTransformUtil()
    
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
  </Student>
</Students>"""
    
    # 更新元素值
    updated_xml = transform.update_element_value(
        xml_content, 
        'Student/StudentName', 
        '张三（已更新）'
    )
    print("更新后的 XML:")
    print(updated_xml)
    print()


if __name__ == '__main__':
    print("\n")
    print("*" * 60)
    print("* XML 工具使用示例")
    print("*" * 60)
    print("\n")
    
    # 运行所有示例
    example_xsd_validation()
    example_xml_parsing()
    example_xml_creation()
    example_field_mapping()
    example_course_mapping()
    example_choice_mapping()
    example_xml_conversion()
    example_xml_modification()
    
    print("=" * 60)
    print("所有示例执行完毕")
    print("=" * 60)
