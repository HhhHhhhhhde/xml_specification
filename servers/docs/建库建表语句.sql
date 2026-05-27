-- 1. 创建 C 院系的数据库 (如果不存在则创建，并设置字符集支持中文)
CREATE DATABASE IF NOT EXISTS db_dept_c DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE db_dept_c;

-- 2. 创建账户表 (Account)
-- 根据文档 表3-10 设计
CREATE TABLE Account (
    acc VARCHAR(12) PRIMARY KEY COMMENT '账户名',
    passwd VARCHAR(12) COMMENT '密码',
    CreateDate TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='院系C账户表';

-- 3. 创建学生表 (Student)
-- 根据文档 表3-11 设计
CREATE TABLE Student (
    Sno VARCHAR(9) PRIMARY KEY COMMENT '学号',
    Snm VARCHAR(10) COMMENT '姓名',
    Sex VARCHAR(1) COMMENT '性别(M/F/男/女)',
    Sde VARCHAR(40) COMMENT '专业/院系 (注: 文档写varchar(6), 为防止中文专业名超长, 此处适当放大为40)',
    Pwd CHAR(6) COMMENT '密码'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='院系C学生表';

-- 4. 创建课程表 (Course)
-- 根据文档 表3-12 设计
CREATE TABLE Course (
    Cno CHAR(4) PRIMARY KEY COMMENT '课程编号',
    Cnm VARCHAR(40) COMMENT '课程名称',
    Ctm INTEGER COMMENT '课时',
    Cpt INTEGER COMMENT '学分',
    Tec VARCHAR(20) COMMENT '授课老师',
    Pla VARCHAR(18) COMMENT '授课地点',
    Share CHAR(1) COMMENT '共享标记 (1代表共享, 0代表不共享)'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='院系C课程表';

-- 5. 创建选课表 (Choice)
-- 根据文档 表3-11 (注：文档中有两处标为表3-11，此处指选课表)
CREATE TABLE Choice (
    Cno CHAR(4) COMMENT '课程编号',
    Sno CHAR(9) COMMENT '学号',
    Grd INTEGER COMMENT '成绩',
    PRIMARY KEY (Cno, Sno), 
    FOREIGN KEY (Cno) REFERENCES Course(Cno) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (Sno) REFERENCES Student(Sno) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='院系C选课表';

-- ==========================================
-- 以下为方便你进行接口测试的假数据 (Mock Data)
-- ==========================================

-- 插入测试账户
INSERT INTO Account (acc, passwd) VALUES 
('admin_c', '123456'),
('stu_c001', '123456');

-- 插入 C 院系的学生数据
INSERT INTO Student (Sno, Snm, Sex, Sde, Pwd) VALUES 
('C20240001', '张三', '男', '计算机科学', '123456'),
('C20240002', '李思', '女', '软件工程', '123456');

-- 插入 C 院系的课程数据
-- 注意：'C001' 和 'C002' 设置为允许共享 (Share = '1')，'C003' 为院系内部课 (Share = '0')
INSERT INTO Course (Cno, Cnm, Ctm, Cpt, Tec, Pla, Share) VALUES 
('C001', 'MySQL高级应用', 48, 3, '王教授', 'C栋101', '1'),
('C002', '分布式系统', 64, 4, '赵老师', 'C栋202', '1'),
('C003', '院系C导论', 16, 1, '李院长', 'C栋阶梯教室', '0');

-- 插入一条本院系学生的选课记录
INSERT INTO Choice (Cno, Sno, Grd) VALUES 
('C001', 'C20240001', 95);