"""
XML 工具单元测试
测试 XsdValidatorUtil 和 XmlTransformUtil 的功能
"""

import unittest
from utils.xsd_validator_util import XsdValidatorUtil, validate_xml_string
from utils.xml_transform_util import XmlTransformUtil, parse_xml, create_xml


class TestXmlTransformUtil(unittest.TestCase):
    """XmlTransformUtil 测试类"""
    
    def setUp(self):
        """初始化测试"""
        self.transform = XmlTransformUtil()
        
        self.xml_student = """<?xml version="1.0" encoding="UTF-8"?>
<Student>
  <StudentId>A001</StudentId>
  <StudentName>张三</StudentName>
  <Gender>男</Gender>
  <Department>计算机学院</Department>
</Student>"""
        
        self.xml_students = """<?xml version="1.0" encoding="UTF-8"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
  </Student>
  <Student>
    <StudentId>A002</StudentId>
    <StudentName>李四</StudentName>
  </Student>
</Students>"""
    
    def test_parse_xml_to_dict(self):
        """测试 XML 转字典"""
        data = self.transform.parse_xml_to_dict(self.xml_student)
        
        self.assertIsInstance(data, dict)
        self.assertIn('StudentId', data)
        self.assertEqual(data['StudentId'], 'A001')
        self.assertEqual(data['StudentName'], '张三')
    
    def test_parse_xml_list(self):
        """测试 XML 列表解析"""
        items = self.transform.parse_xml_list(self.xml_students, 'Student')
        
        self.assertIsInstance(items, list)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]['StudentId'], 'A001')
        self.assertEqual(items[1]['StudentName'], '李四')
    
    def test_create_xml_from_dict(self):
        """测试从字典创建 XML"""
        data = {
            'StudentId': 'A001',
            'StudentName': '张三',
            'Gender': '男'
        }
        
        xml_content = self.transform.create_xml_from_dict('Student', data)
        
        self.assertIsInstance(xml_content, str)
        self.assertIn('<StudentId>A001</StudentId>', xml_content)
        self.assertIn('<StudentName>张三</StudentName>', xml_content)
    
    def test_create_xml_from_list(self):
        """测试从列表创建 XML"""
        students = [
            {'StudentId': 'A001', 'StudentName': '张三'},
            {'StudentId': 'A002', 'StudentName': '李四'}
        ]
        
        xml_content = self.transform.create_xml_from_list('Students', 'Student', students)
        
        self.assertIn('<Student>', xml_content)
        self.assertIn('A001', xml_content)
        self.assertIn('李四', xml_content)
    
    def test_map_student_data_a_to_unified(self):
        """测试 A 系学生数据映射到统一格式"""
        student_a = {
            'StudentId': 'A001',
            'StudentName': '张三',
            'Gender': '男',
            'Department': '计算机学院'
        }
        
        student_unified = self.transform.map_student_data(student_a, 'A', 'unified')
        
        self.assertEqual(student_unified['Id'], 'A001')
        self.assertEqual(student_unified['Name'], '张三')
        self.assertEqual(student_unified['Sex'], '男')
        self.assertEqual(student_unified['Major'], '计算机学院')
    
    def test_map_student_data_c_to_unified(self):
        """测试 C 系学生数据映射到统一格式"""
        student_c = {
            'Sno': 'C001',
            'Snm': '李小明',
            'Sex': '男',
            'Sde': '管理学院'
        }
        
        student_unified = self.transform.map_student_data(student_c, 'C', 'unified')
        
        self.assertEqual(student_unified['Id'], 'C001')
        self.assertEqual(student_unified['Name'], '李小明')
        self.assertEqual(student_unified['Sex'], '男')
        self.assertEqual(student_unified['Major'], '管理学院')
    
    def test_map_course_data_a_to_unified(self):
        """测试 A 系课程数据映射到统一格式"""
        course_a = {
            'CourseId': 'A001',
            'CourseName': '数据结构',
            'Credit': '3',
            'Teacher': '李教授',
            'Location': '教学楼A301'
        }
        
        course_unified = self.transform.map_course_data(course_a, 'A', 'unified')
        
        self.assertEqual(course_unified['id'], 'A001')
        self.assertEqual(course_unified['name'], '数据结构')
        self.assertEqual(course_unified['credit'], '3')
        self.assertEqual(course_unified['teacher'], '李教授')
    
    def test_map_choice_data_a_to_unified(self):
        """测试 A 系选课数据映射到统一格式"""
        choice_a = {
            'CourseId': 'A001',
            'StudentId': 'A001',
            'Grade': '85'
        }
        
        choice_unified = self.transform.map_choice_data(choice_a, 'A', 'unified')
        
        self.assertEqual(choice_unified['courseId'], 'A001')
        self.assertEqual(choice_unified['studentId'], 'A001')
        self.assertEqual(choice_unified['score'], '85')
    
    def test_xml_to_json(self):
        """测试 XML 转 JSON"""
        json_content = self.transform.xml_to_json(self.xml_student)
        
        self.assertIsInstance(json_content, str)
        self.assertIn('StudentId', json_content)
        self.assertIn('A001', json_content)
    
    def test_json_to_xml(self):
        """测试 JSON 转 XML"""
        json_str = '{"StudentId": "A001", "StudentName": "张三"}'
        xml_content = self.transform.json_to_xml(json_str, 'Student')
        
        self.assertIsInstance(xml_content, str)
        self.assertIn('<StudentId>A001</StudentId>', xml_content)
        self.assertIn('<StudentName>张三</StudentName>', xml_content)
    
    def test_parse_xml_shortcut(self):
        """测试快捷解析函数"""
        data = parse_xml(self.xml_student)
        
        self.assertEqual(data['StudentId'], 'A001')
        self.assertEqual(data['StudentName'], '张三')
    
    def test_create_xml_shortcut(self):
        """测试快捷创建函数"""
        data = {'StudentId': 'A001', 'StudentName': '张三'}
        xml_content = create_xml('Student', data)
        
        self.assertIn('<StudentId>A001</StudentId>', xml_content)


class TestXsdValidatorUtil(unittest.TestCase):
    """XsdValidatorUtil 测试类"""
    
    def setUp(self):
        """初始化测试"""
        self.validator = XsdValidatorUtil()
        
        self.valid_xml = """<?xml version="1.0" encoding="UTF-8"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
  </Student>
</Students>"""
        
        self.invalid_xml = """<?xml version="1.0"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <Invalid>
</Students>"""
    
    def test_validate_xml_string_valid(self):
        """测试验证有效的 XML 字符串"""
        success, message = self.validator.validate_xml_string(self.valid_xml, "")
        
        self.assertTrue(success)
    
    def test_validate_xml_string_invalid(self):
        """测试验证无效的 XML 字符串"""
        # 这个 XML 有解析错误（标签未闭合）
        invalid = "<?xml version=\"1.0\"?><Students><Student>未闭合"
        
        success, message = self.validator.validate_xml_string(invalid, "")
        
        self.assertFalse(success)
    
    def test_validate_element_structure(self):
        """测试验证元素结构"""
        # 注：这个测试需要实际的 XML 文件
        # 这里只是演示用法
        
        expected = {
            'Students': {
                'Student': ['StudentId', 'StudentName']
            }
        }
        
        # 可以扩展为实际的结构验证
        # success, message = self.validator.validate_element_structure(
        #     'sample_students_A.xml',
        #     expected
        # )
        # self.assertTrue(success)
        pass


class TestIntegrationScenarios(unittest.TestCase):
    """集成场景测试"""
    
    def setUp(self):
        """初始化测试"""
        self.transform = XmlTransformUtil()
    
    def test_import_export_cycle(self):
        """测试导入-导出循环"""
        # 原始数据
        original_data = {
            'StudentId': 'A001',
            'StudentName': '张三',
            'Gender': '男',
            'Department': '计算机学院'
        }
        
        # 1. 数据转 XML
        xml_content = self.transform.create_xml_from_dict('Student', original_data)
        
        # 2. XML 解析回数据
        parsed_data = self.transform.parse_xml_to_dict(xml_content)
        
        # 3. 验证数据一致
        self.assertEqual(original_data['StudentId'], parsed_data['StudentId'])
        self.assertEqual(original_data['StudentName'], parsed_data['StudentName'])
    
    def test_cross_system_mapping(self):
        """测试跨系统数据映射"""
        # A 系统数据
        student_a = {
            'StudentId': 'A001',
            'StudentName': '张三',
            'Gender': '男',
            'Department': '计算机学院'
        }
        
        # 映射到统一格式
        student_unified = self.transform.map_student_data(student_a, 'A', 'unified')
        
        # 映射回 A 系统
        student_a_restored = self.transform.map_student_data(student_unified, 'unified', 'A')
        
        # 验证数据一致（映射回的字段）
        self.assertEqual(student_a_restored['StudentId'], 'A001')
        self.assertEqual(student_a_restored['StudentName'], '张三')
    
    def test_batch_processing(self):
        """测试批量处理"""
        # 多个学生的数据
        students = [
            {'StudentId': 'A001', 'StudentName': '张三', 'Gender': '男', 'Department': '计算机学院'},
            {'StudentId': 'A002', 'StudentName': '李四', 'Gender': '女', 'Department': '计算机学院'},
            {'StudentId': 'A003', 'StudentName': '王五', 'Gender': '男', 'Department': '计算机学院'}
        ]
        
        # 批量映射
        unified_students = [
            self.transform.map_student_data(s, 'A', 'unified') for s in students
        ]
        
        # 验证映射结果
        self.assertEqual(len(unified_students), 3)
        self.assertEqual(unified_students[0]['Id'], 'A001')
        self.assertEqual(unified_students[1]['Name'], '李四')


if __name__ == '__main__':
    # 运行测试
    unittest.main(verbosity=2)
