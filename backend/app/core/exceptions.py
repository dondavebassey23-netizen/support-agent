# raised when someone registers with an email that already exists
class EmailAlreadyRegisteredError(Exception):
    # nothing extra needed, the class name explains the problem
    pass