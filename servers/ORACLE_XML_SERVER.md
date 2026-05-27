# Oracle XMLServer

该服务对应作业中的 Oracle/B 系统，使用 `studentB.xsd`、`classB.xsd`、`choiceB.xsd`
作为本地 XML 格式约束。

## 依赖

```bash
pip install -r servers/utils/requirements.txt
```

真实连接 Oracle 时还需要安装 `oracledb`，已写入 requirements。

## 环境变量

```bash
export ORACLE_USER=system
export ORACLE_PASSWORD='your_password'
export ORACLE_DSN='127.0.0.1:1521/FREEPDB1'
export ORACLE_XML_PORT=5003
```

`ORACLE_DSN` 按你的 Oracle 服务名调整，例如 `10.60.254.40:1521/FREEPDB1`。

## 启动

```bash
python servers/oracle_xml_server.py
```

默认监听 `0.0.0.0:5003`。

## 接口

### 健康检查

```http
GET /health
```

### 导出学生 XML

```http
GET /xml/students
```

返回 B 系统格式：

```xml
<Students>
  <Student>
    <StudentId>...</StudentId>
    <StudentName>...</StudentName>
    <Gender>...</Gender>
    <Major>...</Major>
    <Password>...</Password>
  </Student>
</Students>
```

### 导出课程 XML

```http
GET /xml/courses
GET /xml/courses?share=1
```

`share=1` 只返回 `ShareFlag = '1'` 的共享课程。

### 导出选课 XML

```http
GET /xml/choices
```

### 导入/更新学生 XML

```http
POST /xml/students
Content-Type: application/xml
```

请求体必须符合 `studentB.xsd`。服务会用 `MERGE` 写入 `Students` 表。

### 导入/更新选课 XML

```http
POST /xml/choices
Content-Type: application/xml
```

请求体必须符合 `choiceB.xsd`。服务会用 `MERGE` 写入 `Choices` 表。

## 表字段约定

服务默认使用以下 Oracle 表和列：

- `Students(StudentId, StudentName, Gender, Major, Password)`
- `Courses(CourseId, CourseName, Hours, Credit, Teacher, Location, ShareFlag)`
- `Choices(CourseId, StudentId, Grade)`

如果实际建表时使用了其他列名，需要同步修改 `OracleRepository` 中的 SQL。
