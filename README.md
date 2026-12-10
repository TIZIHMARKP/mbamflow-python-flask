
# MbamFlow Backend


MbamFlow is a fintech backend I built to understand how money actually moves behind the scenes. I already built a similar system using Spring Boot and React during my Academic internship but I rebuilt it in Python using Flask to challenge myself. The name is inspired by Mbam, a word used in some Grassfields dialects in the NW Grassfields of Cameroon to refer to money, combined with Flow & money that movves fast, safely and without stress between different currencies across the world

I researched how real banks handle money and tried my best to apply those same principles while building this project as I was learning, while also focusing on security, proper auditing, and ensuring that money is never lost or created out of nowhere

## Project Description

The system allows users to create accounts in different currencies. When a user creates an account, they get a default amount of 1000 just for demonstration purposes. Users can send money to other people, convert money between their own accounts using live exchange rates, and manage a virtual card

**What MbamFlow can do right now:**

1. Users can register and log in securely. I am using JSON Web Tokens for authentication. Passwords are hashed using bcrypt, and the system also captures the users telephone number, gender, and date of birth during registration

2. Users can create multiple accounts, each in a different currency. The currency is stored directly on the account, and all balances are stored as integers in minor units. This means if you have 10 dollars and 50 cents, the database stores 1050. This prevents the rounding errors that happen when you use floating point numbers

3. Transfers. A user can send money to another user using their account number. The system checks for sufficient balance, calculates a small transaction fee, and if the currencies are different, it uses a live exchange rate to convert the money

4. Conversions. If a user wants to move money between their own accounts, for example from their USD wallet to their XAF wallet, they use the conversion endpoint. This is separate from the transfer endpoint because you are not sending money to someone else, you are just changing the currency inside your own wallet

5. Virtual Cards. A user can create only one active card. The card creation requires a minimum funding amount of 10 dollars, and that money is pulled strictly from the users USD account. The system generates a 16 digit card number that passes the Luhn algorithm check. I do not store the raw card number or the CVV in the database. I encrypt them using AES 256 encryption, and when the user wants to see their card details, the backend decrypts them and sends them back. The user sets a 4 digit pin during card creation, and it is hashed before being stored

6. Card top up and card spending. A user can load money onto their card from their USD wallet. When they spend money using the card, they must provide their 4 digit pin. The system verifies the pin, deducts the money from the card balance, and then settles that money back into the users USD wallet. This keeps the money in the system and ensures that no money just disappears

7. Card deletion. You cannot destroy money, so when a user deletes their card, the system refunds any remaining balance back to the users USD wallet. The card is then soft deleted, meaning it is marked as inactive instead of being erased from the database. This preserves the transaction history for auditing purposes

8. Transaction history. Users can view all their transactions, transactions for a specific account, or transactions for their card. I added pagination so the backend does not crash when a user has thousands of transactions

## Project Structure

I used a layered architecture so that each part of the code has one clear job. The folders are explained below

**The app folder** is the main package. Inside it, the extensions file holds the database object, the migration object, and the JWT manager. The ***config file*** pulls the environment variables like the database URL and the encryption key. The ***init file*** is the application factory that creates the Flask app and registers all the blueprints

**The models folder** holds the database tables. I have four models. User, Account, Card, and Transaction. These are the only places where the database schema is defined

**The repositories folder** is the only place where the code talks directly to the database. For example, the account repository handles finding an account by the users ID or by the account number. The card repository handles finding active cards. This was done to keep the database queries out of the services and routes

**The services folder** is where the business logic lives. For example, the transfer service checks if the sender has enough money, calculates the fee, gets the exchange rate, moves the money, and writes a transaction record. The route handler does not do any of this, it just calls the service by importing it

**The routes folder** handles the HTTP requests. It reads the incoming JSON, validates the data using schemas, calls the correct service, and returns the JSON response. The blueprints for authentication, accounts, transfers, conversions, cards, and transactions are all registered here

**The schemas folder** contains the Marshmallow schemas. These are used to validate incoming data. For example, the card schema ensures that the pin is exactly four digits, and the transfer schema ensures that the account number and the amount are present

**The clients folder** holds the exchange rate client. This client fetches live exchange rates from an external API. I added a simple in memory cache with a time to live so the system does not make a new API call for every single request. If the external API goes down, the system falls back to the last known rate

**The utils folder** holds helper functions. For example, the security file has the password hashing functions, the card utilities file generates the card numbers and expiry dates, and the encryption file handles the AES encryption and decryption for the card details

**The migrations folder** is managed by Alembic, which tracks changes to the database models. Whenever a model changes, I run flask db migrate and flask db upgrade to update the PostgreSQL database

## Key Engineering Decisions

I want to explain why some of the code looks the way it does, because these are the things that actually matter in a bank application.

***Money is stored in minor units***. This means I never store 10.50 in the database, I store 1050. This avoids floating point errors that can cause money to be lost.

***Every financial mutation is protected by an idempotency key***. If a user clicks send twice because of a slow network, the backend sees the same key and returns the original transaction instead of charging them again.

***The card pin and the user password are hashed using bcrypt***. They are never stored in plain text.

***The card number and the CVV are encrypted using AES 256***. They are stored as encrypted strings in the database. The raw values are only decrypted when the user explicitly asks to view their card details.

***The card is soft deleted***. This means when a user removes their card, the row stays in the database but is marked as inactive. This is required because the transaction history must point to a real card row.

***Transfers between the users own accounts are blocked on the transfer endpoint***. If a user tries to send money to their own account number, the system tells them to use the conversion endpoint instead

## System Design and Documentation

| Document | Content |
| --- | --- |
| [API Documentation](docs/api.md) | All endpoints, requests, responses + screenshots |
| [Development Log](docs/development-log.md) | Errors I encountered and how I fixed them |
| [System Design Diagrams](docs/diagrams/) | All Draw.io diagrams |

All diagrams are in `docs/diagrams/` drawn with Draw.io

- [Architecture Diagram](docs/diagrams/1_architecture-diagram.drawio)
- [Use Case Diagram](docs/diagrams/2_use-case-diagram.drawio)
- [Class Diagram](docs/diagrams/3-class-diagram.drawio)
- [Sequence Diagram](docs/diagrams/4-sequence-diagram.drawio)
- [State Machine Diagram](docs/diagrams/5-state-machine-diagram.drawio)
- [Deployment Diagram](docs/diagrams/6-deployment-diagram.drawio)


## How to Run the Project

- First, make sure you have Python and PostgreSQL installed on your machine. Create a database in PostgreSQL called mbamflow_db

- Clone this repository and create a virtual environment. Activate the virtual environment and install the dependencies using pip install followed by the packages. I use Flask, Flask SQLAlchemy, Flask Migrate, Flask JWT Extended, psycopg, python dotenv, bcrypt, cryptography, requests, and marshmallow

- Create a file called dot env in the root of the project. This file should contain the following variables. The secret key for the app, the JWT secret key, the database URL which points to your PostgreSQL database, the exchange rate API URL and key, the cache seconds for the exchange rate, the welcome bonus amount in minor units, and the card encryption key

- The card encryption key must be a valid Fernet key. You can generate one by running a small python script that prints Fernet dot generate key dot decode

- After the environment is set up, run the database migrations. Run flask db upgrade to apply all the migrations and create the tables. Then run python run dot py to start the server on port 8082

You can test the health endpoint by visiting the health route in your browser. It should return a JSON response showing that the database is connected

## What I Learned

I built this project to understand how real fintech systems work, not just how to make a route return a response. I learned about row locking and how to prevent double spending. I learned about idempotency and why it matters when networks fail. I learned how to store sensitive card details securely using encryption, and how to keep an audit trail by soft deleting records

---
**Author:** Tizih Mark 
**Last Updated:** December 6, 2026
**Status:** Still in Development


![Initial setup](./docs/screenshots/1_set-up.png)

This readme will be updated as the project is in progress