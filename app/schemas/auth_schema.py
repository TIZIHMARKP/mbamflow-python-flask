import re
from marshmallow import Schema, fields, validate, ValidationError

def password_strength_validation(password):

    if len(password) < 8:

        raise ValidationError("password must be >= 8 characters long")
    if not re.search(r'[A-Z]', password):

        raise ValidationError('password must contain at least one uppercase letter')
    if not re.search(r'[a-z]', password):

        raise ValidationError('password must contain at least one lowercase letter')
    if not re.search(r'[0-9]', password):

        raise ValidationError('password must contain at least one number')
    if not re.search(r'[^A-Za-z0-9]', password):     # regex x-ter not a letter or number

        raise ValidationError('password must contain at least one special character')
    return password


class RegisterSchema(Schema):
    firstname = fields.String(required = True, validate = validate.Length(min = 2, max = 50))
    lastname = fields.String(required = True, validate = validate.Length(min = 2, max = 50))
    email = fields.Email(required = True)
    password = fields.String(required = True, validate = password_strength_validation)

    # optional feilds for user profile in json format
    gender = fields.String(required = False, allow_none = True)
    dob = fields.Date(required = False, allow_none = True)
    tel = fields.String(required = False, allow_none = True)


class LoginSchema(Schema):
    email = fields.Email(required = True)
    password = fields.String(required = True)

