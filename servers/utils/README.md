# XML 工具包文档

## 概述

XML 工具包提供了两个核心工具类：
- **XsdValidatorUtil**: 用于验证 XML 是否符合 XSD Schema
- **XmlTransformUtil**: 用于进行 XML 数据格式转换和映射

## 安装和配置

### 依赖包

基础功能不需要额外依赖（使用 Python 内置 xml 模块）。

如果需要完整的 XSD 验证功能，请安装 lxml：
```bash
pip install lxml
```

### 导入工具

```python
from utils import XsdValidatorUtil, XmlTransformUtil
from utils import validate_xml, parse_xml, create_xml
```

## XsdValidatorUtil 使用指南

### 1. 验证 XML 文件与 XSD 文件

```python
from utils import XsdValidatorUtil

validator = XsdValidatorUtil()

# 验证 XML 文件是否符合 XSD
success, message = validator.validate_xml_with_xsd(
    xml_file='sample_students_A.xml',
    xsd_file='schema-spec/studentA.xsd'
)

if success:
    print("验证通过")
else:
    print(f"验证失败: {message}")
```

### 2. 验证 XML 字符串

```python
xml_content = """<?xml version="1.0"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
  </Student>
</Students>"""

success, message = validator.validate_xml_string(xml_content, xsd_content)
```

### 3. 验证 XML 元素结构

```python
# 定义期望的元素结构
expected = {
    'Students': {
        'Student': ['StudentId', 'StudentName', 'Gender', 'Department']
    }
}

success, message = validator.validate_element_structure(
    xml_file='sample_students_A.xml',
    expected_elements=expected
)
```

### 4. 获取所有验证错误

```python
errors = validator.get_validation_errors(
    xml_file='sample_students_A.xml',
    xsd_file='schema-spec/studentA.xsd'
)

for error in errors:
    print(error)
```

### 5. 快捷函数

```python
from utils import validate_xml, validate_xml_string

# 快捷验证文件
result = validate_xml('data.xml', 'schema.xsd')

# 快捷验证字符串
result = validate_xml_string(xml_content, xsd_content)
```

## XmlTransformUtil 使用指南

### 1. 解析 XML 为字典

```python
from utils import XmlTransformUtil, parse_xml

transform = XmlTransformUtil()

# 解析 XML 字符串
xml_content = """<?xml version="1.0"?>
<Student>
  <StudentId>A001</StudentId>
  <StudentName>张三</StudentName>
</Student>"""

data = transform.parse_xml_to_dict(xml_content)
# 结果: {'StudentId': 'A001', 'StudentName': '张三'}

# 或使用快捷函数
data = parse_xml(xml_content)
```

### 2. 解析 XML 文件为字典

```python
data = transform.parse_xml_file_to_dict('sample_students_A.xml')
```

### 3. 解析 XML 列表结构

```python
data = transform.parse_xml_list(xml_content, item_name='Student')
# 返回包含所有 Student 元素的列表
```

### 4. 从字典创建 XML

```python
from utils import create_xml

student_dict = {
    'StudentId': 'A001',
    'StudentName': '张三',
    'Gender': '男',
    'Department': '计算机学院'
}

xml_content = transform.create_xml_from_dict('Student', student_dict, pretty=True)
# 或使用快捷函数
xml_content = create_xml('Student', student_dict)
```

### 5. 从列表创建 XML

```python
students = [
    {'StudentId': 'A001', 'StudentName': '张三'},
    {'StudentId': 'A002', 'StudentName': '李四'}
]

xml_content = transform.create_xml_from_list(
    root_name='Students',
    item_name='Student',
    items=students
)
```

## 系统间数据映射

### 1. 学生数据映射

支持 A、B、C 三个系统之间以及与统一格式的映射。

```python
from utils import transform_student

# A 系统学生数据
student_a = {
    'StudentId': 'A001',
    'StudentName': '张三',
    'Gender': '男',
    'Department': '计算机学院'
}

# 映射到统一格式
student_unified = transform.map_student_data(student_a, source_system='A', target_system='unified')
# 结果: {'Id': 'A001', 'Name': '张三', 'Sex': '男', 'Major': '计算机学院'}

# 或使用快捷函数
student_unified = transform_student(student_a, 'A', 'unified')
```

#### 字段映射规则

| A系统 | B系统 | C系统 | 统一格式 |
|------|------|------|---------|
| StudentId | StudentId | Sno | Id |
| StudentName | StudentName | Snm | Name |
| Gender | Gender | Sex | Sex |
| Department | Major | Sde | Major |
| AccountName | Password | Pwd | - |

### 2. 课程数据映射

```python
# A 系统课程数据
course_a = {
    'CourseId': 'A001',
    'CourseName': '数据结构',
    'Credit': '3',
    'Teacher': '李教授',
    'Location': '教学楼A301'
}

# 映射到统一格式
course_unified = transform.map_course_data(course_a, source_system='A', target_system='unified')
# 结果: {'id': 'A001', 'name': '数据结构', 'credit': '3', 'teacher': '李教授', 'location': '教学楼A301'}
```

#### 课程字段映射规则

| A系统 | B系统 | C系统 | 统一格式 |
|------|------|------|---------|
| CourseId | CourseId | Cno | id |
| CourseName | CourseName | Cnm | name |
| Credit | Credit | Cpt | credit |
| Teacher | Teacher | Tec | teacher |
| Location | Location | Pla | location |
| ShareFlag | ShareFlag | Share | - |

### 3. 选课数据映射

```python
# A 系统选课数据
choice_a = {
    'CourseId': 'A001',
    'StudentId': 'A001',
    'Grade': '85'
}

# 映射到统一格式
choice_unified = transform.map_choice_data(choice_a, source_system='A', target_system='unified')
# 结果: {'courseId': 'A001', 'studentId': 'A001', 'score': '85'}
```

## XML 和 JSON 转换

### XML 转 JSON

```python
xml_content = """<?xml version="1.0"?>
<Student>
  <StudentId>A001</StudentId>
  <StudentName>张三</StudentName>
</Student>"""

json_content = transform.xml_to_json(xml_content)
# 结果: {"StudentId": "A001", "StudentName": "张三"}
```

### JSON 转 XML

```python
json_str = '{"StudentId": "A002", "StudentName": "李四"}'

xml_content = transform.json_to_xml(json_str, root_name='Student')
```

## XML 修改操作

### 更新元素值

```python
xml_content = """<?xml version="1.0"?>
<Students>
  <Student>
    <StudentId>A001</StudentId>
    <StudentName>张三</StudentName>
  </Student>
</Students>"""

# 更新 StudentName
updated_xml = transform.update_element_value(
    xml_content,
    'Student/StudentName',
    '张三（已更新）'
)
```

### 添加新元素

```python
updated_xml = transform.add_element(
    xml_content,
    'Student',
    'Gender',
    '男'
)
```

## 在 Flask 应用中使用

### 示例：XML 导入接口

```python
from flask import Flask, request, jsonify
from utils import XsdValidatorUtil, XmlTransformUtil

app = Flask(__name__)
validator = XsdValidatorUtil()
transform = XmlTransformUtil()

@app.route('/xml/import', methods=['POST'])
def xml_import():
    """导入 XML 数据"""
    try:
        xml_content = request.data.decode('utf-8')
        
        # 1. 验证 XML
        success, message = validator.validate_xml_string(xml_content, "")
        if not success:
            return jsonify({'success': False, 'message': message}), 400
        
        # 2. 解析 XML
        data = transform.parse_xml_to_dict(xml_content)
        
        # 3. 处理数据...
        
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/xml/export', methods=['GET'])
def xml_export():
    """导出 XML 数据"""
    try:
        # 获取数据并转换为 XML
        data = {'StudentId': 'A001', 'StudentName': '张三'}
        xml_content = transform.create_xml_from_dict('Student', data)
        
        return xml_content, 200, {'Content-Type': 'application/xml'}
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
```

### 示例：数据映射接口

```python
@app.route('/data/transform', methods=['POST'])
def transform_data():
    """转换数据格式"""
    try:
        data = request.json
        source_system = data.get('source_system')
        target_system = data.get('target_system')
        entity_type = data.get('entity_type')
        entity_data = data.get('data')
        
        # 选择映射函数
        if entity_type == 'student':
            result = transform.map_student_data(entity_data, source_system, target_system)
        elif entity_type == 'course':
            result = transform.map_course_data(entity_data, source_system, target_system)
        elif entity_type == 'choice':
            result = transform.map_choice_data(entity_data, source_system, target_system)
        else:
            return jsonify({'success': False, 'message': '未知的实体类型'}), 400
        
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
```

## 常见场景

### 场景 1: 导入 A 系统数据并映射到统一格式

```python
# 1. 读取 A 系统 XML 文件
students = transform.parse_xml_list(
    open('sample_students_A.xml').read(),
    'Student'
)

# 2. 映射每个学生到统一格式
unified_students = []
for student in students:
    unified = transform.map_student_data(student, 'A', 'unified')
    unified_students.append(unified)

# 3. 创建统一格式 XML
unified_xml = transform.create_xml_from_list(
    'Students',
    'Student',
    unified_students
)
```

### 场景 2: 跨系选课数据转换

```python
# 1. 解析请求的统一格式数据
choice_unified = parse_xml(request.data.decode('utf-8'))

# 2. 映射到目标系统格式（如 A 系统）
choice_a = transform.map_choice_data(choice_unified, 'unified', 'A')

# 3. 创建 A 系统格式 XML 发送给 A 系统
xml_to_send = transform.create_xml_from_dict('Choice', choice_a)
```

### 场景 3: 汇总各系统数据

```python
# 1. 分别读取 A、B、C 系统的 XML
data_a = transform.parse_xml_file_to_dict('sample_students_A.xml')
data_b = transform.parse_xml_file_to_dict('sample_students_B.xml')
data_c = transform.parse_xml_file_to_dict('sample_students_C.xml')

# 2. 映射到统一格式并合并
unified_data = {
    'students': [
        transform.map_student_data(data_a, 'A', 'unified'),
        transform.map_student_data(data_b, 'B', 'unified'),
        transform.map_student_data(data_c, 'C', 'unified')
    ]
}

# 3. 创建统一格式 XML 或 JSON
unified_json = transform.json_to_xml(json.dumps(unified_data), 'UnifiedData')
```

## 错误处理

所有方法都可能抛出异常，建议使用 try-except 块：

```python
try:
    data = transform.parse_xml_to_dict(xml_content)
except ET.ParseError as e:
    print(f"XML 解析错误: {e}")
except Exception as e:
    print(f"未预期的错误: {e}")
```

## 性能考虑

- 对于大型 XML 文件（>10MB），建议使用流式处理或分块读取
- 对于频繁的验证操作，可以缓存 XSD Schema 对象
- 使用 lxml 而非内置 xml 模块以获得更好性能

## 许可证

本工具包由数据集成团队开发，仅供学习和项目使用。

## 版本历史

### v1.0.0
- 初始版本
- 支持 XSD 验证
- 支持 XML 解析和创建
- 支持系统间数据映射
- 支持 XML-JSON 转换
