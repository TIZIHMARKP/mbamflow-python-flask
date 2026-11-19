import time
import requests
from decimal import Decimal
from flask import current_app
from app.errors import ExternalServiceError

class ExchangeRateClient:
    def __init__(self):
        self.cache = {}   # key: 'USD_EUR'  =>  value: { 'rate': Decimal, 'saved_at': float }

    def get_rate(self, base: str, target: str) -> Decimal:
        if base == target:
            return Decimal('1.0')

        cache_key = base + '_' + target
        ttl = current_app.config["FX_CACHE_SECONDS"]    # ttl = time to live

        # verifying in cache 
        entry = self.cache.get(cache_key)

        if entry is not None:
            age = time.time() - entry['saved_at']
            if age < ttl:
                return entry['rate']

        # if no catche data we call the FX API
        try:
            url = current_app.config["FX_API_URL"]
            url = url + "?apikey=" + current_app.config["FX_API_KEY"]
            url = url + '&base_currency=' + base

            response = requests.get(url, timeout=5)
            response.raise_for_status()
            data = response.json()

            rate = Decimal(str(data["data"][target]["value"]))

            self.cache[cache_key] = {"rate": rate, "saved_at": time.time()}

            return rate

        except (requests.RequestException, KeyError, ValueError) as e:
            # if API failed we reuse the old cached value of the currency if it's available
            if entry is not None:
                return entry['rate']
            
            raise ExternalServiceError(
                'the exchange rate service is down and there is no cached rate available'
            ) from e


fx_client = ExchangeRateClient()

    # pass