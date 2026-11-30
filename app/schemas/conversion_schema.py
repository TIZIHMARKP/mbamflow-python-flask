
from marshmallow import Schema, fields

class ConversionRequestSchema(Schema):
    
    from_currency = fields.String(required = True)
    to_currency = fields.String(required = True)
    amount_minor = fields.Integer(required = True)

    