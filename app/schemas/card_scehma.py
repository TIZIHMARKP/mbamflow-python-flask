
from marshmallow import Schema, fields, validate

class CreateCardSchema(Schema):
    pin = fields.String(
        required = True,
        validate = validate.Regexp(
            r'^\d{4}$',
            error = "PIN must be exactly 4 digits"
        )
    )

class CardDebitSchema(Schema):

    amount_minor = fields.Integer(required = True)
    pin = fields.String(required = True)
