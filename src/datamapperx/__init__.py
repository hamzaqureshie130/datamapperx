"""
datamapperx - A reusable Python library that maps dictionary data to Python objects.
"""
from .exceptions import MappingError
from .mapper import map_to
from .utils import dict_to_obj

__version__ = "0.1.0"
__all__ = ["map_to", "MappingError", "dict_to_obj"]
