"""
Web parsers for visa portals
"""
from .base_parser import BaseParser
from .evisa_parser import EVISAParser

__all__ = ["BaseParser", "EVISAParser"]
