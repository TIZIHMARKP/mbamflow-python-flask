
from marshmallow import Schema, fields

class CardDebitSchema(Schema):

    amount_minor = fields.Integer(required = True)
    pin = fields.String(required = True)

    