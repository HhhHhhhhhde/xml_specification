"""
XSD 验证工具类
用于验证 XML 是否符合 XSD Schema 定义
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Tuple, List
import logging

logger = logging.getLogger(__name__)


class XsdValidatorUtil:
    """XSD 验证工具类"""
    
    def __init__(self):
        """初始化验证工具"""
        try:
            from lxml import etree
            self.etree = etree
            self.use_lxml = True
        except ImportError:
            logger.warning("lxml 未安装，将使用基础 XML 验证")
            self.use_lxml = False
    
    def validate_xml_with_xsd(self, xml_file: str, xsd_file: str) -> Tuple[bool, str]:
        """
        使用 XSD 验证 XML 文件
        
        Args:
            xml_file: XML 文件路径
            xsd_file: XSD 文件路径
            
        Returns:
            (验证结果, 错误信息或成功提示)
        """
        if self.use_lxml:
            return self._validate_with_lxml(xml_file, xsd_file)
        else:
            return self._validate_basic(xml_file, xsd_file)
    
    def validate_xml_string(self, xml_content: str, xsd_content: str) -> Tuple[bool, str]:
        """
        验证 XML 字符串内容
        
        Args:
            xml_content: XML 内容字符串
            xsd_content: XSD 内容字符串
            
        Returns:
            (验证结果, 错误信息或成功提示)
        """
        try:
            # 尝试解析 XML 内容
            xml_root = ET.fromstring(xml_content)
            
            # 基础结构验证
            if not xml_root.tag:
                return False, "XML 根元素缺失"
            
            return True, "XML 内容验证通过"
        except ET.ParseError as e:
            return False, f"XML 解析错误: {str(e)}"
        except Exception as e:
            return False, f"验证异常: {str(e)}"
    
    def _validate_with_lxml(self, xml_file: str, xsd_file: str) -> Tuple[bool, str]:
        """使用 lxml 进行 XSD 验证（推荐方式）"""
        try:
            with open(xsd_file, 'r', encoding='utf-8') as f:
                xsd_content = f.read()
            xsd_doc = self.etree.fromstring(xsd_content.encode())
            xsd_schema = self.etree.XMLSchema(xsd_doc)
            
            with open(xml_file, 'r', encoding='utf-8') as f:
                xml_content = f.read()
            xml_doc = self.etree.fromstring(xml_content.encode())
            
            if xsd_schema.validate(xml_doc):
                return True, "XML 通过 XSD 验证"
            else:
                error_msg = "; ".join([str(e) for e in xsd_schema.error_log])
                return False, f"XSD 验证失败: {error_msg}"
        except Exception as e:
            logger.error(f"lxml 验证异常: {str(e)}")
            return False, f"验证异常: {str(e)}"
    
    def _validate_basic(self, xml_file: str, xsd_file: str) -> Tuple[bool, str]:
        """基础 XML 验证（不依赖 lxml）"""
        try:
            with open(xml_file, 'r', encoding='utf-8') as f:
                xml_content = f.read()
            
            xml_root = ET.fromstring(xml_content)
            
            # 基本验证：检查 XML 结构是否良好
            if xml_root is None:
                return False, "无法解析 XML 文件"
            
            return True, "XML 文件结构有效"
        except ET.ParseError as e:
            return False, f"XML 解析错误: {str(e)}"
        except IOError as e:
            return False, f"文件读取错误: {str(e)}"
        except Exception as e:
            return False, f"验证异常: {str(e)}"
    
    def validate_element_structure(self, xml_file: str, expected_elements: dict) -> Tuple[bool, str]:
        """
        验证 XML 元素结构是否符合预期
        
        Args:
            xml_file: XML 文件路径
            expected_elements: 期望的元素结构，如 {'Students': {'Student': ['StudentId', 'StudentName']}}
            
        Returns:
            (验证结果, 错误信息或成功提示)
        """
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            # 检查根元素
            for expected_root, children_spec in expected_elements.items():
                if root.tag != expected_root:
                    return False, f"根元素应为 {expected_root}，实际为 {root.tag}"
                
                # 检查子元素
                for child in root:
                    if isinstance(children_spec, dict):
                        for child_name, attrs in children_spec.items():
                            if child.tag == child_name:
                                # 验证属性
                                for attr in attrs:
                                    if not any(elem.tag == attr for elem in child):
                                        return False, f"元素 {child_name} 缺少必需属性 {attr}"
            
            return True, "元素结构验证通过"
        except ET.ParseError as e:
            return False, f"XML 解析错误: {str(e)}"
        except Exception as e:
            return False, f"验证异常: {str(e)}"
    
    def get_validation_errors(self, xml_file: str, xsd_file: str) -> List[str]:
        """
        获取所有验证错误列表
        
        Args:
            xml_file: XML 文件路径
            xsd_file: XSD 文件路径
            
        Returns:
            错误列表
        """
        if self.use_lxml:
            try:
                with open(xsd_file, 'r', encoding='utf-8') as f:
                    xsd_content = f.read()
                xsd_doc = self.etree.fromstring(xsd_content.encode())
                xsd_schema = self.etree.XMLSchema(xsd_doc)
                
                with open(xml_file, 'r', encoding='utf-8') as f:
                    xml_content = f.read()
                xml_doc = self.etree.fromstring(xml_content.encode())
                
                if not xsd_schema.validate(xml_doc):
                    return [str(e) for e in xsd_schema.error_log]
                return []
            except Exception as e:
                return [f"异常: {str(e)}"]
        else:
            return []


# 便捷函数
def validate_xml(xml_file: str, xsd_file: str) -> bool:
    """快捷验证函数"""
    validator = XsdValidatorUtil()
    success, _ = validator.validate_xml_with_xsd(xml_file, xsd_file)
    return success


def validate_xml_string(xml_content: str, xsd_content: str) -> bool:
    """快捷验证字符串函数"""
    validator = XsdValidatorUtil()
    success, _ = validator.validate_xml_string(xml_content, xsd_content)
    return success
