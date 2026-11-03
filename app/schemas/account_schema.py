
from marshmallow import Schema, fields, validate

class CreateAccountSchema(Schema):
    currency = fields.String(
        required = True, 
        validate = validate.OneOf([
            "USD", "EUR", "GBP", "XAF", "NGN", "INR"
        ])    # ZAR = South Africa Rand, KES = Kenyan Shilling, INR = Indian Rupee, XOF = West African Franc, CNY = Chinese Yuan
    )

    account_name = fields.String(
        required = True, validate =validate.Length(min = 2, max = 100)
    )

    label = fields.String(required=False, allow_none=True)
    
