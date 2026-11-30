from marshmallow import Schema, fields, validate, ValidationError

class RegisterSchema(Schema):
    firstname = fields.String(required = True, validate = validate.Length(min = 2, max = 50))
    lastname = fields.String(required = True, validate = validate.Length(min = 2, max = 50))
    email = fields.Email(required = True)
    password = fields.String(required = True, validate = validate.Length(min = 6))

    # optional feilds for user profile in json format
    gender = fields.String(required = False, allow_none = True)
    dob = fields.Date(required = False, allow_none = True)
    tel = fields.String(required = False, allow_none = True)


class LoginSchema(Schema):
    email = fields.Email(required = True)
    password = fields.String(required = True)

