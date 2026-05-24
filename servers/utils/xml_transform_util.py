"""
XML 转换工具类
用于进行 XML 数据格式转换、映射和处理
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, List, Tuple, Any, Optional
import json
import logging

logger = logging.getLogger(__name__)


class XmlTransformUtil:
    """XML 转换工具类"""
    
    def __init__(self):
        """初始化转换工具"""
        self.namespaces = {}
    
    # ===================== XML 生成方法 =====================
    
    def create_xml_from_dict(self, root_name: str, data: Dict, pretty: bool = True) -> str:
        """
        从字典创建 XML 字符串
        
        Args:
            root_name: XML 根元素名称
            data: 数据字典，支持嵌套结构
            pretty: 是否格式化输出
            
        Returns:
            XML 字符串
        """
        try:
            root = ET.Element(root_name)
            self._dict_to_xml(root, data)
            
            xml_str = ET.tostring(root, encoding='unicode')
            
            if pretty:
                xml_str = self._pretty_print_xml(xml_str)
            
            return xml_str
        except Exception as e:
            logger.error(f"创建 XML 失败: {str(e)}")
            raise
    
    def create_xml_from_list(self, root_name: str, item_name: str, items: List[Dict], pretty: bool = True) -> str:
        """
        从列表创建 XML 字符串
        
        Args:
            root_name: XML 根元素名称
            item_name: 每个项目元素名称
            items: 项目列表，每个项目为字典
            pretty: 是否格式化输出
            
        Returns:
            XML 字符串
        """
        try:
            root = ET.Element(root_name)
            
            for item in items:
                item_elem = ET.SubElement(root, item_name)
                self._dict_to_xml(item_elem, item)
            
            xml_str = ET.tostring(root, encoding='unicode')
            
            if pretty:
                xml_str = self._pretty_print_xml(xml_str)
            
            return xml_str
        except Exception as e:
            logger.error(f"创建 XML 列表失败: {str(e)}")
            raise
    
    # ===================== XML 解析方法 =====================
    
    def parse_xml_to_dict(self, xml_content: str) -> Dict:
        """
        将 XML 转换为字典
        
        Args:
            xml_content: XML 内容字符串
            
        Returns:
            字典对象
        """
        try:
            root = ET.fromstring(xml_content)
            return self._xml_to_dict(root)
        except ET.ParseError as e:
            logger.error(f"XML 解析失败: {str(e)}")
            raise
    
    def parse_xml_file_to_dict(self, xml_file: str) -> Dict:
        """
        将 XML 文件转换为字典
        
        Args:
            xml_file: XML 文件路径
            
        Returns:
            字典对象
        """
        try:
            with open(xml_file, 'r', encoding='utf-8') as f:
                content = f.read()
            return self.parse_xml_to_dict(content)
        except IOError as e:
            logger.error(f"文件读取失败: {str(e)}")
            raise
    
    def parse_xml_list(self, xml_content: str, item_name: str) -> List[Dict]:
        """
        解析 XML 列表结构
        
        Args:
            xml_content: XML 内容字符串
            item_name: 列表项元素名称
            
        Returns:
            字典列表
        """
        try:
            root = ET.fromstring(xml_content)
            items = []
            
            for item_elem in root.findall(item_name):
                items.append(self._xml_to_dict(item_elem))
            
            return items
        except Exception as e:
            logger.error(f"XML 列表解析失败: {str(e)}")
            raise
    
    # ===================== XML 数据映射方法 =====================
    
    def transform_xml_mapping(self, xml_content: str, field_mapping: Dict[str, str]) -> str:
        """
        根据字段映射转换 XML
        
        Args:
            xml_content: 原始 XML 内容
            field_mapping: 字段映射关系，如 {'旧字段': '新字段'}
            
        Returns:
            转换后的 XML 字符串
        """
        try:
            data = self.parse_xml_to_dict(xml_content)
            transformed = self._apply_mapping(data, field_mapping)
            return self.create_xml_from_dict('root', transformed)
        except Exception as e:
            logger.error(f"XML 映射转换失败: {str(e)}")
            raise
    
    def map_student_data(self, student_dict: Dict, source_system: str, target_system: str) -> Dict:
        """
        学生数据系统间映射
        
        Args:
            student_dict: 学生数据字典
            source_system: 源系统 ('A', 'B', 'C')
            target_system: 目标系统 ('A', 'B', 'C', 'unified')
            
        Returns:
            映射后的学生数据
        """
        mapping_rules = {
            ('A', 'unified'): {
                'StudentId': 'Id',
                'StudentName': 'Name',
                'Gender': 'Sex',
                'Department': 'Major'
            },
            ('B', 'unified'): {
                'StudentId': 'Id',
                'StudentName': 'Name',
                'Gender': 'Sex',
                'Major': 'Major'
            },
            ('C', 'unified'): {
                'Sno': 'Id',
                'Snm': 'Name',
                'Sex': 'Sex',
                'Sde': 'Major'
            },
            ('unified', 'A'): {
                'Id': 'StudentId',
                'Name': 'StudentName',
                'Sex': 'Gender',
                'Major': 'Department'
            },
            ('unified', 'B'): {
                'Id': 'StudentId',
                'Name': 'StudentName',
                'Sex': 'Gender',
                'Major': 'Major'
            },
            ('unified', 'C'): {
                'Id': 'Sno',
                'Name': 'Snm',
                'Sex': 'Sex',
                'Major': 'Sde'
            }
        }
        
        mapping = mapping_rules.get((source_system, target_system), {})
        return self._apply_mapping(student_dict, mapping)
    
    def map_course_data(self, course_dict: Dict, source_system: str, target_system: str) -> Dict:
        """
        课程数据系统间映射
        
        Args:
            course_dict: 课程数据字典
            source_system: 源系统 ('A', 'B', 'C')
            target_system: 目标系统 ('A', 'B', 'C', 'unified')
            
        Returns:
            映射后的课程数据
        """
        mapping_rules = {
            ('A', 'unified'): {
                'CourseId': 'id',
                'CourseName': 'name',
                'Credit': 'credit',
                'Teacher': 'teacher',
                'Location': 'location'
            },
            ('B', 'unified'): {
                'CourseId': 'id',
                'CourseName': 'name',
                'Credit': 'credit',
                'Teacher': 'teacher',
                'Location': 'location'
            },
            ('C', 'unified'): {
                'Cno': 'id',
                'Cnm': 'name',
                'Cpt': 'credit',
                'Tec': 'teacher',
                'Pla': 'location'
            },
            ('unified', 'A'): {
                'id': 'CourseId',
                'name': 'CourseName',
                'credit': 'Credit',
                'teacher': 'Teacher',
                'location': 'Location'
            },
            ('unified', 'B'): {
                'id': 'CourseId',
                'name': 'CourseName',
                'credit': 'Credit',
                'teacher': 'Teacher',
                'location': 'Location'
            },
            ('unified', 'C'): {
                'id': 'Cno',
                'name': 'Cnm',
                'credit': 'Cpt',
                'teacher': 'Tec',
                'location': 'Pla'
            }
        }
        
        mapping = mapping_rules.get((source_system, target_system), {})
        return self._apply_mapping(course_dict, mapping)
    
    def map_choice_data(self, choice_dict: Dict, source_system: str, target_system: str) -> Dict:
        """
        选课数据系统间映射
        
        Args:
            choice_dict: 选课数据字典
            source_system: 源系统 ('A', 'B', 'C')
            target_system: 目标系统 ('A', 'B', 'C', 'unified')
            
        Returns:
            映射后的选课数据
        """
        mapping_rules = {
            ('A', 'unified'): {
                'CourseId': 'courseId',
                'StudentId': 'studentId',
                'Grade': 'score'
            },
            ('B', 'unified'): {
                'CourseId': 'courseId',
                'StudentId': 'studentId',
                'Grade': 'score'
            },
            ('C', 'unified'): {
                'Cno': 'courseId',
                'Sno': 'studentId',
                'Grd': 'score'
            },
            ('unified', 'A'): {
                'courseId': 'CourseId',
                'studentId': 'StudentId',
                'score': 'Grade'
            },
            ('unified', 'B'): {
                'courseId': 'CourseId',
                'studentId': 'StudentId',
                'score': 'Grade'
            },
            ('unified', 'C'): {
                'courseId': 'Cno',
                'studentId': 'Sno',
                'score': 'Grd'
            }
        }
        
        mapping = mapping_rules.get((source_system, target_system), {})
        return self._apply_mapping(choice_dict, mapping)
    
    # ===================== XML 修改方法 =====================
    
    def update_element_value(self, xml_content: str, element_path: str, new_value: str) -> str:
        """
        更新 XML 元素值
        
        Args:
            xml_content: XML 内容字符串
            element_path: 元素路径，如 'Student/StudentId'
            new_value: 新值
            
        Returns:
            修改后的 XML 字符串
        """
        try:
            root = ET.fromstring(xml_content)
            parts = element_path.split('/')
            
            elem = root
            for part in parts[:-1]:
                elem = elem.find(part)
                if elem is None:
                    raise ValueError(f"找不到路径: {'/'.join(parts[:parts.index(part)+1])}")
            
            target = elem.find(parts[-1])
            if target is None:
                raise ValueError(f"找不到元素: {parts[-1]}")
            
            target.text = new_value
            
            return ET.tostring(root, encoding='unicode')
        except Exception as e:
            logger.error(f"更新元素值失败: {str(e)}")
            raise
    
    def add_element(self, xml_content: str, parent_path: str, element_name: str, element_value: str) -> str:
        """
        添加新的 XML 元素
        
        Args:
            xml_content: XML 内容字符串
            parent_path: 父元素路径
            element_name: 新元素名称
            element_value: 新元素值
            
        Returns:
            修改后的 XML 字符串
        """
        try:
            root = ET.fromstring(xml_content)
            parent = root.find(parent_path) if parent_path else root
            
            if parent is None:
                raise ValueError(f"找不到父元素: {parent_path}")
            
            new_elem = ET.SubElement(parent, element_name)
            new_elem.text = element_value
            
            return ET.tostring(root, encoding='unicode')
        except Exception as e:
            logger.error(f"添加元素失败: {str(e)}")
            raise
    
    # ===================== 辅助方法 =====================
    
    def _dict_to_xml(self, parent: ET.Element, data: Dict) -> None:
        """递归将字典转换为 XML 元素"""
        for key, value in data.items():
            if isinstance(value, dict):
                elem = ET.SubElement(parent, key)
                self._dict_to_xml(elem, value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        elem = ET.SubElement(parent, key)
                        self._dict_to_xml(elem, item)
                    else:
                        elem = ET.SubElement(parent, key)
                        elem.text = str(item)
            else:
                elem = ET.SubElement(parent, key)
                elem.text = str(value) if value is not None else ""
    
    def _xml_to_dict(self, element: ET.Element) -> Dict:
        """递归将 XML 元素转换为字典"""
        result = {}
        
        for child in element:
            if len(child) > 0:
                child_dict = self._xml_to_dict(child)
            else:
                child_dict = child.text or ""
            
            if child.tag in result:
                if not isinstance(result[child.tag], list):
                    result[child.tag] = [result[child.tag]]
                result[child.tag].append(child_dict)
            else:
                result[child.tag] = child_dict
        
        return result if result else (element.text or "")
    
    def _apply_mapping(self, data: Dict, mapping: Dict[str, str]) -> Dict:
        """应用字段映射"""
        mapped = {}
        for old_key, new_key in mapping.items():
            if old_key in data:
                mapped[new_key] = data[old_key]
        return mapped
    
    def _pretty_print_xml(self, xml_str: str) -> str:
        """格式化 XML 输出"""
        try:
            dom = minidom.parseString(xml_str)
            return dom.toprettyxml(indent="  ")
        except:
            return xml_str
    
    def xml_to_json(self, xml_content: str) -> str:
        """将 XML 转换为 JSON"""
        try:
            data = self.parse_xml_to_dict(xml_content)
            return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"XML 转 JSON 失败: {str(e)}")
            raise
    
    def json_to_xml(self, json_content: str, root_name: str = 'root') -> str:
        """将 JSON 转换为 XML"""
        try:
            data = json.loads(json_content)
            return self.create_xml_from_dict(root_name, data)
        except Exception as e:
            logger.error(f"JSON 转 XML 失败: {str(e)}")
            raise


# 便捷函数
def parse_xml(xml_content: str) -> Dict:
    """快捷解析函数"""
    return XmlTransformUtil().parse_xml_to_dict(xml_content)


def create_xml(root_name: str, data: Dict) -> str:
    """快捷创建函数"""
    return XmlTransformUtil().create_xml_from_dict(root_name, data)


def transform_student(student_dict: Dict, source: str, target: str) -> Dict:
    """快捷学生映射函数"""
    return XmlTransformUtil().map_student_data(student_dict, source, target)
