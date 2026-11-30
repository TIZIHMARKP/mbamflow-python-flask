import time
import requests
from decimal import Decimal
from flask import current_app
from app.errors import ExternalServiceError

class ExchangeRateClient:
    def __init__(self):
        self.cache = {}   # key: 'USD_EUR'  =>  value: { 'rate': Decimal, 'saved_at': float }
        self.all_rates_cache = None
        self.all_rates_saved_at = 0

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

            base_url = current_app.config["FX_API_URL"]
            api_key = current_app.config["FX_API_KEY"]

            url = base_url + "?apikey=" + api_key + "&base_currency=" + base

            
            response = requests.get(url, timeout = 5)
            response.raise_for_status()
            data = response.json()

            rate_as_text = data["data"][target]["value"]
            rate = Decimal(rate_as_text)

            self.cache[cache_key] = {
                "rate": rate, 
                "saved_at": time.time()
            }

            return rate

        except (requests.RequestException, KeyError, ValueError) as e:
            # if API failed, the old cached value of the currency if it's available would be used again
            if entry is not None:
                return entry['rate']
            
            raise ExternalServiceError(
                'the exchange rate service is down and there is no cached rate available'
            ) from e


    def get_all_rates(self) -> dict:

        ttl = current_app.config["FX_CACHE_SECONDS"]

        if self.all_rates_cache is not None:
            age = time.time() - self.all_rates_saved_at
            if age < ttl:
                return self.all_rates_cache

        try:
            base_url = current_app.config["FX_API_URL"]
            api_key = current_app.config["FX_API_KEY"]

            url = base_url + "?apikey=" + api_key + "&base_currency=USD"

            response = requests.get(url, timeout = 5)
            response.raise_for_status()
            data = response.json()

            supported_currencies = current_app.config["SUPPORTED_CURRENCIES"]
            
            rates_dict = {}
            for currency in supported_currencies:

                if currency in data["data"]:
                    rate_as_text = data["data"][currency]["value"]
                    rate_as_number = float(rate_as_text)
                    rates_dict[currency] = rate_as_number

                else:
                    rates_dict[currency] = 0.0

            self.all_rates_cache = rates_dict
            self.all_rates_saved_at = time.time()

            return rates_dict

        except (requests.RequestException, KeyError, ValueError) as e:

            if self.all_rates_cache is not None:
                return self.all_rates_cache
            
            raise ExternalServiceError('the exchange rate service is down') from e



fx_client = ExchangeRateClient()

    # pass