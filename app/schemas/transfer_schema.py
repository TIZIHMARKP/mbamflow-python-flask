
from marshmallow import Schema, fields

class TransferRequestSchema(Schema):

    recipient_account_number = fields.String(required = True)

    from_currency = fields.String(required = True)

    amount_minor = fields.Integer(required = True)

    # pass


