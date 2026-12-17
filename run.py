import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()

app = create_app(os.getenv("APP_ENV", "development"))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8082))
    debug = os.getenv("APP_ENV", "development") == "development"
    app.run(host = '0.0.0.0', port = port, debug = debug)

    