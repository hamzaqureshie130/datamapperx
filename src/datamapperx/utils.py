import logging


def get_logger(name: str) -> logging.Logger:
    """
    Configures and returns a basic logger.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

def dict_to_obj(cls, data: dict, custom_map=None, ignore=None):
    """
    Helper function to wrap map_to from mapper.
    """
    # Import inside to avoid circular dependency
    from .mapper import map_to
    return map_to(cls, data, custom_map, ignore)
