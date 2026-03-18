import logging
import inspect
from .exceptions import MappingError
from .utils import get_logger

logger = get_logger(__name__)


def map_to(cls, data: dict, custom_map=None, ignore=None):
    """
    Maps a dictionary to a Python object of the given class.
    
    :param cls: The target class to map the data to.
    :param data: The dictionary containing the data.
    :param custom_map: A dictionary mapping source keys to target attribute names.
    :param ignore: A list of target attribute names to ignore during mapping.
    :return: An instance of `cls` populated with data.
    :raises MappingError: If required fields are missing or type conversion fails.
    """
    if not isinstance(data, dict):
        raise MappingError(f"Expected dict, got {type(data).__name__}")
        
    custom_map = custom_map or {}
    ignore = ignore or []
    
    logger.info(f"Starting mapping to {cls.__name__}")
    
    mapped_data = {}
    
    # Process custom mappings first
    for source_key, target_key in custom_map.items():
        if source_key in data:
            mapped_data[target_key] = data[source_key]
            
    # Process remaining data
    for key, value in data.items():
        if key not in custom_map:
            target_key = key
            if target_key not in mapped_data:
                mapped_data[target_key] = value
            
    # Filter out ignored fields
    filtered_data = {k: v for k, v in mapped_data.items() if k not in ignore}
    
    # Try to extract the constructor signature
    try:
        sig = inspect.signature(cls)
        # Handle cases where get_annotations is not available on Python 3.9- or custom objects
        if hasattr(inspect, "get_annotations"):
            hints = inspect.get_annotations(cls)
        else:
            hints = getattr(cls, "__annotations__", {})
    except Exception as e:
        raise MappingError(f"Could not inspect class {cls.__name__}: {str(e)}")
        
    init_kwargs = {}
    for param_name, param in sig.parameters.items():
        if param_name == 'self':
            continue
            
        if param_name in filtered_data:
            value = filtered_data[param_name]
            
            # Type Conversion & Nested mapping
            expected_type = hints.get(param_name) or (param.annotation if param.annotation != inspect.Parameter.empty else None)
            
            if expected_type is not None and expected_type != getattr(type(value), '__origin__', type(value)):
                 # Handle nested class mapping
                 is_builtin = expected_type in (str, int, float, bool, list, dict, set, tuple)
                 if isinstance(value, dict) and inspect.isclass(expected_type) and not is_builtin:
                     try:
                         value = map_to(expected_type, value)
                     except Exception as e:
                         raise MappingError(f"Failed to map nested object for field '{param_name}': {str(e)}")
                 elif expected_type is not None and value is not None:
                     # Basic type conversion
                     try:
                         if callable(expected_type) and not is_builtin:
                             pass # usually objects are mapped via the nested logic above, but safety fallback
                         elif callable(expected_type):
                             value = expected_type(value)
                     except Exception as e:
                         raise MappingError(f"Failed to convert field '{param_name}' to {expected_type.__name__}: {str(e)}")
            
            init_kwargs[param_name] = value
            
        elif param.default == inspect.Parameter.empty:
            if param_name not in ignore:
                raise MappingError(f"Missing required field: '{param_name}'")
                
    try:
        obj = cls(**init_kwargs)
        logger.info(f"Successfully mapped to {cls.__name__}")
        return obj
    except Exception as e:
        logger.error(f"Error instantiating {cls.__name__}: {str(e)}")
        raise MappingError(f"Error instantiating {cls.__name__}: {str(e)}")
