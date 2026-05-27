# MySQL XMLServer

该服务对应作业中的 MySQL/C 系统，使用 `studentC.xsd`、`classC.xsd`、`choiceC.xsd`
作为本地 XML 格式约束。

## 依赖

```bash
pip install -r servers/utils/requirements.txt
```

*真实连接 MySQL 依赖* *​`PyMySQL`​* *库，已写入 requirements.*

## 环境变量

Bash

```
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD='your_password'
export MYSQL_DATABASE='db_dept_c'
export MYSQL_XML_PORT=5004
```

## 启动

Bash

```
python servers/mysql_xml_server.py
```

默认监听 `0.0.0.0:5004` (避开了 B 系统的 5003 端口)。

## 接口

### 健康检查

HTTP

```
GET /health
```

### 导出学生 XML

HTTP

```
GET /xml/students
```

返回 C 系统格式 (使用 `studentC.xsd` 校验)：

XML

```
<Students>
  <Student>
    <Sno>...</Sno>
    <Snm>...</Snm>
    <Sex>...</Sex>
    <Sde>...</Sde>
    <Pwd>...</Pwd>
  </Student>
</Students>
```

### 导出课程 XML

HTTP

```
GET /xml/courses
GET /xml/courses?share=1
```

`share=1` 只返回 `Share = '1'` 的共享课程。格式校验对应 `classC.xsd`。

### 导出选课 XML

HTTP

```
GET /xml/choices
```

### 导入/更新选课 XML

HTTP

```
POST /xml/choices
Content-Type: application/xml
```

请求体必须符合 `choiceC.xsd`，服务会用 `ON DUPLICATE KEY UPDATE` 写入 `Choice` 表。

## 数据库表
建库建表语句, 见: docs/建库建表语句.sql