import re

class Validator:
    @staticmethod
    def validate_product_name(name):
        return bool(re.match(r"^[A-Za-zА-Яа-я0-9\s]{2,50}$", name))

    @staticmethod
    def validate_number(value):
        return bool(re.match(r"^\d+$", str(value)))