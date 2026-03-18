import pytest
from datamapperx.mapper import map_to
from datamapperx.utils import dict_to_obj
from datamapperx.exceptions import MappingError

class UserProfile:
    def __init__(self, username: str, age: int, is_active: bool = True):
        self.username = username
        self.age = age
        self.is_active = is_active

class Address:
    def __init__(self, city: str, zip_code: str):
        self.city = city
        self.zip_code = zip_code

class UserWithAddress:
    def __init__(self, id: int, profile: UserProfile, address: Address):
        self.id = id
        self.profile = profile
        self.address = address

def test_basic_mapping():
    data = {"username": "john_doe", "age": 30, "is_active": False}
    user = map_to(UserProfile, data)
    assert user.username == "john_doe"
    assert user.age == 30
    assert user.is_active is False

def test_missing_required_field():
    data = {"username": "jane_doe"}
    with pytest.raises(MappingError) as exc_info:
        map_to(UserProfile, data)
    assert "Missing required field: 'age'" in str(exc_info.value)

def test_ignore_fields():
    # is_active will be ignored, so the default value True will be used
    data = {"username": "admin", "age": 40, "is_active": False}
    user = map_to(UserProfile, data, ignore=["is_active"])
    assert user.username == "admin"
    assert user.age == 40
    assert user.is_active is True

def test_custom_mapping():
    data = {"user_name": "smith", "user_age": 25}
    custom_map = {"user_name": "username", "user_age": "age"}
    user = map_to(UserProfile, data, custom_map=custom_map)
    assert user.username == "smith"
    assert user.age == 25

def test_type_conversion():
    data = {"username": "alice", "age": "28"} # age is string
    user = map_to(UserProfile, data)
    assert user.username == "alice"
    assert user.age == 28 # Converted to int

def test_nested_mapping():
    data = {
        "id": "101",
        "profile": {"username": "bob", "age": 35},
        "address": {"city": "New York", "zip_code": "10001"}
    }
    user = map_to(UserWithAddress, data)
    assert user.id == 101
    assert isinstance(user.profile, UserProfile)
    assert user.profile.username == "bob"
    assert user.profile.age == 35
    assert isinstance(user.address, Address)
    assert user.address.city == "New York"
    assert user.address.zip_code == "10001"

def test_dict_to_obj_util():
    data = {"username": "util_user", "age": 50}
    user = dict_to_obj(UserProfile, data)
    assert user.username == "util_user"
    assert user.age == 50

def test_invalid_input():
    with pytest.raises(MappingError):
        map_to(UserProfile, ["list", "instead", "of", "dict"])
