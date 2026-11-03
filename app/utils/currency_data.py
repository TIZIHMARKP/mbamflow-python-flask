
CURRENCY_METADATA = {
    "USD": {"name": "United States Dollar", "symbol": "$"},

    "EUR": {'name': "Euro", "symbol": '€'},

    "GBP": {'name': "British Pound", "symbol": '£'},

    "XAF": {"name": "Central African CFA Franc", 'symbol': "FCFA"},

    "NGN": {"name": 'Nigerian Naira', "symbol": "₦"},

    'INR': {"name": "Indian Rupee", "symbol": "₹"},
}


def get_currency_info(code: str):
    
    return CURRENCY_METADATA.get(code, {"name": "currency unknown", "symbol": "?"})