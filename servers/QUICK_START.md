# XML 工具包快速开始指南

## 📦 包含的工具

本工具包包含两个核心 Python 模块：

1. **XsdValidatorUtil** - XML Schema (XSD) 验证工具
2. **XmlTransformUtil** - XML 数据格式转换和映射工具

## 🚀 快速开始

### 1. 安装依赖

```bash
# 基础安装（仅需要 Flask）
pip install flask

# 完整安装（推荐，包括 lxml 以获得更好的 XSD 验证）
pip install -r utils/requirements.txt
```

### 2. 导入工具

```python
from utils import XsdValidatorUtil, XmlTransformUtil

# 或导入快捷函数
from utils import validate_xml, parse_xml, create_xml
```

### 3. 基本使用

#### 验证 XML

```python
from utils import XsdValidatorUtil

validator = XsdValidatorUtil()

# 验证 XML 文件
success, message = validator.validate_xml_with_xsd(
    xml_file='data.xml',
    xsd_file='schema.xsd'
)

if success:
    print("✓ XML 验证通过")
else:
    print(f"✗ XML 验证失败: {message}")
```

#### 解析 XML

```python
from utils import XmlTransformUtil, parse_xml

transform = XmlTransformUtil()

# 解析 XML 字符串
xml_content = """<?xml version="1.0"?>
<Student>
  <StudentId>A001</StudentId>
  <StudentName>张三</StudentName>
</Student>"""

data = parse_xml(xml_content)
print(data)  # {'StudentId': 'A001', 'StudentName': '张三'}
```

#### 创建 XML

```python
from utils import create_xml

student_data = {
    'StudentId': 'A001',
    'StudentName': '张三',
    'Gender': '男'
}

xml_content = create_xml('Student', student_data)
print(xml_content)
```

#### 数据映射

```python
from utils import XmlTransformUtil

transform = XmlTransformUtil()

# A 系统学生数据
student_a = {
    'StudentId': 'A001',
    'StudentName': '张三',
    'Gender': '男',
    'Department': '计算机学院'
}

# 映射到统一格式
student_unified = transform.map_student_data(student_a, 'A', 'unified')

print(student_unified)
# 结果: {'Id': 'A001', 'Name': '张三', 'Sex': '男', 'Major': '计算机学院'}
```

## 📋 文件清单

```
utils/
├── __init__.py                  # 包初始化文件
├── xsd_validator_util.py        # XSD 验证工具
├── xml_transform_util.py        # XML 转换工具
├── example_usage.py             # 详细使用示例
├── test_xml_tools.py           # 单元测试
├── requirements.txt            # 依赖包列表
└── README.md                   # 详细文档
```

## 🎯 常见使用场景

### 场景 1: 导入 XML 数据到数据库

```python
from utils import XmlTransformUtil, XsdValidatorUtil

transform = XmlTransformUtil()
validator = XsdValidatorUtil()

# 1. 读取 XML 文件
with open('students.xml', 'r') as f:
    xml_content = f.read()

# 2. 验证 XML
success, msg = validator.validate_xml_string(xml_content, "")
if not success:
    print(f"验证失败: {msg}")
    exit()

# 3. 解析数据
students = transform.parse_xml_list(xml_content, 'Student')

# 4. 导入数据库
for student in students:
    db.insert_student(student)
```

### 场景 2: 导出数据为 XML

```python
from utils import XmlTransformUtil

transform = XmlTransformUtil()

# 1. 从数据库读取数据
students = db.get_all_students()

# 2. 转换为 XML
xml_content = transform.create_xml_from_list('Students', 'Student', students)

# 3. 保存到文件
with open('students_export.xml', 'w') as f:
    f.write(xml_content)
```

### 场景 3: 系统间数据转换

```python
from utils import XmlTransformUtil

transform = XmlTransformUtil()

# 从 A 系统获取学生数据
student_a = {
    'StudentId': 'A001',
    'StudentName': '张三',
    'Gender': '男',
    'Department': '计算机学院'
}

# 转换为 C 系统格式
student_c = transform.map_student_data(student_a, 'A', 'C')

print(student_c)
# 需要通过 unified 格式作为中间转换
# A -> unified -> C
```

## 🔧 在 Flask 中集成

```python
from flask import Flask, request, jsonify
from utils import XmlTransformUtil, XsdValidatorUtil

app = Flask(__name__)
transform = XmlTransformUtil()
validator = XsdValidatorUtil()

@app.route('/import', methods=['POST'])
def import_data():
    try:
        # 获取 XML 数据
        xml_content = request.data.decode('utf-8')
        
        # 验证
        success, msg = validator.validate_xml_string(xml_content, "")
        if not success:
            return jsonify({'error': msg}), 400
        
        # 解析
        data = transform.parse_xml_to_dict(xml_content)
        
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/export', methods=['GET'])
def export_data():
    try:
        # 获取数据
        data = {'StudentId': 'A001', 'StudentName': '张三'}
        
        # 转换为 XML
        xml_content = transform.create_xml_from_dict('Student', data)
        
        return xml_content, 200, {'Content-Type': 'application/xml'}
    except Exception as e:
        return jsonify({'error': str(e)}), 500
```

## 📊 系统间数据映射规则

### 学生字段映射

| A系统 | B系统 | C系统 | 统一格式 |
|------|------|------|---------|
| StudentId | StudentId | Sno | Id |
| StudentName | StudentName | Snm | Name |
| Gender | Gender | Sex | Sex |
| Department | Major | Sde | Major |

### 课程字段映射

| A系统 | B系统 | C系统 | 统一格式 |
|------|------|------|---------|
| CourseId | CourseId | Cno | id |
| CourseName | CourseName | Cnm | name |
| Credit | Credit | Cpt | credit |
| Teacher | Teacher | Tec | teacher |
| Location | Location | Pla | location |

### 选课字段映射

| A系统 | B系统 | C系统 | 统一格式 |
|------|------|------|---------|
| CourseId | CourseId | Cno | courseId |
| StudentId | StudentId | Sno | studentId |
| Grade | Grade | Grd | score |

## 🧪 运行测试

```bash
# 运行所有测试
python -m pytest utils/test_xml_tools.py -v

# 运行特定测试
python -m pytest utils/test_xml_tools.py::TestXmlTransformUtil -v

# 带覆盖率的测试
python -m pytest utils/test_xml_tools.py --cov=utils
```

## 📖 查看详细文档

- [详细 README](utils/README.md) - 完整 API 文档
- [集成指南](INTEGRATION_GUIDE.md) - Flask 集成示例
- [使用示例](utils/example_usage.py) - 各种使用场景示例

## 🔗 相关路径

- **Schema 文件**: `schema-spec/`
  - `studentA.xsd`, `studentB.xsd`, `studentC.xsd`
  - `classA.xsd`, `classB.xsd`, `classC.xsd`
  - `choiceA.xsd`, `choiceB.xsd`, `choiceC.xsd`
  - `formatStudent.xsd`, `formatClass.xsd`, `formatClassChoice.xsd`

- **示例数据**: 根目录
  - `sample_students_A.xml`, `sample_courses_A.xml`, `sample_choices_A.xml`
  - `sample_students_B.xml`, `sample_courses_B.xml`, `sample_choices_B.xml`
  - `sample_students_C.xml`, `sample_courses_C.xml`, `sample_choices_C.xml`
  - `sample_students_unified.xml`, `sample_classes_unified.xml`, `sample_choices_unified.xml`

## 💡 最佳实践

1. **错误处理**: 总是使用 try-except 块包装 XML 操作
2. **验证**: 在导入前验证 XML，在导出前验证数据
3. **日志**: 记录验证失败和转换错误，便于调试
4. **缓存**: 对于频繁使用的 Schema，缓存验证器对象
5. **性能**: 对于大文件使用流式处理，不要一次性加载到内存

## 🐛 故障排查

### 问题 1: ImportError

```
ModuleNotFoundError: No module named 'utils'
```

**解决**: 确保 utils 目录在 Python 路径中
```python
import sys
sys.path.insert(0, '.')
from utils import XmlTransformUtil
```

### 问题 2: lxml 安装失败

```
Failed to build lxml
```

**解决**: 使用预编译的 wheel 包
```bash
pip install --only-binary :all: lxml
```

### 问题 3: XML 编码错误

**解决**: 确保 XML 声明正确，使用 UTF-8 编码

```python
xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<root>...</root>"""
```

## 📞 支持和反馈

如有问题或建议，请参考：
- README.md - 详细文档
- example_usage.py - 代码示例
- test_xml_tools.py - 测试用例

## 📄 许可证

本工具包用于学习和项目开发。

---

**最后更新**: 2024年
**版本**: 1.0.0
