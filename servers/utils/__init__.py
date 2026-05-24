"""
XML 工具包
包含 XSD 验证和 XML 转换功能
"""

from .xsd_validator_util import XsdValidatorUtil, validate_xml, validate_xml_string
from .xml_transform_util import XmlTransformUtil, parse_xml, create_xml, transform_student

__all__ = [
    'XsdValidatorUtil',
    'XmlTransformUtil',
    'validate_xml',
    'validate_xml_string',
    'parse_xml',
    'create_xml',
    'transform_student'
]

__version__ = '1.0.0'
