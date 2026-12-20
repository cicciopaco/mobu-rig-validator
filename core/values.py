# core/values.py -- reading values that MotionBuilder returns either plain or
# wrapped in a property object (value in .Data). Pure Python (no pyfbsdk).


def unwrap(value):
    """The plain value: value.Data for a property object, otherwise value itself."""
    return value.Data if hasattr(value, "Data") else value


def as_bool(value):
    """True/False from a plain value or a property object. None counts as False."""
    return bool(unwrap(value))
