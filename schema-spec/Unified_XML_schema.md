# 统一 XML Schema 定义

## 统一 XML 结构说明

### 课程统一格式
```xml
<Courses>
  <Course>
    <Id>...</Id>
    <Name>...</Name>
    <Time>...</Time>
    <Score>...</Score>
    <Teacher>...</Teacher>
    <Location>...</Location>
  </Course>
</Courses>
```

### 学生统一格式
```xml
<Students>
  <Student>
    <Id>...</Id>
    <Name>...</Name>
    <Major>...</Major>
  </Student>
</Students>
```

### 选课统一格式
```xml
<Choices>
  <Choice>
    <Sid>...</Sid>
    <Cid>...</Cid>
    <Score>...</Score>
  </Choice>
</Choices>
```

## 统一 XSD 文件列表
- `formatClass.xsd`：集成服务器统一课程格式验证
- `formatStudent.xsd`：集成服务器统一学生格式验证
- `formatClassChoice.xsd`：集成服务器统一选课格式验证
- `studentA.xsd`：A 服务器学生格式验证
- `studentB.xsd`：B 服务器学生格式验证
- `studentC.xsd`：C 服务器学生格式验证
- `classA.xsd`：A 服务器课程格式验证
- `classB.xsd`：B 服务器课程格式验证
- `classC.xsd`：C 服务器课程格式验证
- `choiceA.xsd`：A 服务器选课格式验证
- `choiceB.xsd`：B 服务器选课格式验证
- `choiceC.xsd`：C 服务器选课格式验证

## 字段映射建议
- `studentId`：A 系 `学号` / B 系 `学号` / C 系 `Sno`
- `studentName`：A 系 `姓名` / B 系 `姓名` / C 系 `Snm`
- `major`：A 系 `院系` / B 系 `专业` / C 系 `Sde`
- `courseId`：A 系 `课程编号` / B 系 `编号` / C 系 `Cno`
- `courseName`：A 系 `课程名称` / B 系 `名称` / C 系 `Cnm`
- `credit`：A 系 `学分` / B 系 `学分` / C 系 `Cpt`
- `teacher`：A 系 `授课老师` / B 系 `老师` / C 系 `Tec`
- `location`：A 系 `授课地点` / B 系 `地点` / C 系 `Pla`
- `shareFlag`：A 系 `共享` / B 系 `共享` / C 系 `Share`
- `grade`：A 系 `成绩` / B 系 `得分` / C 系 `Grd`
