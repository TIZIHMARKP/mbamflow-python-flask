# MbamFlow API Endpoints

This document lists every endpoint I have built and tested in the MbamFlow backend. I have grouped them by feature so it is easy to find what you are looking for. All requests and responses are in JSON format

Before I list the endpoints, I want to explain a few general rules about the API. All protected endpoints require a JWT token in the Authorization header. The format is Bearer followed by the token. Every endpoint that moves money, whether it is a transfer, a conversion, a card top up, or a card debit, requires an Idempotency Key header. This is a unique string that you generate on the frontend, and it prevents the same request from being charged twice if the network fails and the user clicks send again

All money amounts are sent and returned in minor units. This means if you want to send 10 dollars and 50 cents, you send 1050 in the request body. This is how real fintech systems work, because it prevents floating point errors

---

## Section 1: Authentication

These endpoints handle creating a user and logging in. They do not require a token

### 1.1 Register a User
Method: POST
Endpoint: /api/v1/auth/register
Access: Public

This endpoint creates a new user. It accepts firstname, lastname, email, password, and optionally telephone, gender, and date of birth. The password is hashed with bcrypt before saving. The system also generates a unique tag for the user based on their first name. If the tag already exists, it appends a fallback value

On success, the endpoint returns the new user details, including the uid, firstname, lastname, email, tag, telephone, gender, and date of birth. The password and its hash is not returned

![Register User](./screenshots/1_3-registerUser.png)

### 1.2 Login
Method: POST
Endpoint: /api/v1/auth/login
Access: Public

This endpoint accepts an email and a password. It checks the database for a user with that email, then compares the provided password with the stored hash. If they match, it returns a JWT access token. The token contains the users uid as the identity. The token is valid for thirty minutes

If the email does not exist or the password is wrong, the endpoint returns a generic message saying invalid email or password. I do this on purpose so an attacker cannot tell which one was wrong

![Login User](./screenshots/1_4-loginUser.png)

---

## Section 2: Accounts

These endpoints deal with the users wallet accounts. All of them require a JWT token

### 2.1 Create an Account
Method: POST
Endpoint: /api/v1/accounts/
Access: Any logged in user

This endpoint creates a new account for the user in a specific currency. It accepts a currency code like USD, EUR, GBP, NGN, XAF, or INR. The system checks that the user does not already have an account in that currency. If this is the first account in that currency for that user, it creates the account and adds the welcome bonus, which by default is one thousand units in minor units, so one thousand dollars

The account gets a unique ten digit account number and a name. The account number is what other users will use to send money to this account

![Create a wallet Account](./screenshots/2_1-accountCreated.png)

### 2.2 Get My Accounts
Method: GET
Endpoint: /api/v1/accounts/
Access: Any logged in user

This returns all accounts that belong to the logged in user. Each account includes the account name, account number, currency, balance, label, and creation date. The balance is returned in whole units, so if the database stores one thousand and fifty minor units, the response shows ten dollars and fifty cents

![Get Account](./screenshots/2_2-getAccounts.png)

### 2.3 Get Exchange Rates
Method: GET
Endpoint: /api/v1/accounts/rates
Access: Any logged in user

This endpoint returns the current exchange rates for the supported currencies. It uses the external exchange rate API and caches/stores the result for a few minutes. The rates are based on USD, so USD always returns one point zero. The response looks like a simple object where the keys are currency codes and the values are the rates


![Get Exchange Rates](./screenshots/5_2-rates.png)

### 2.4 Convert Currency
Method: POST
Endpoint: /api/v1/accounts/convert
Access: Any logged in user
Requires Idempotency Key header

This endpoint moves money between two of the users own accounts, for example from their USD wallet to their XAF wallet. It accepts from currency, to currency, and amount in minor units. The system finds both accounts, checks that the user has enough money, calculates a one percent fee with a minimum of one cent, fetches the exchange rate, and updates both balances

It returns a receipt with the transaction id, type, status, creation date, source amount and currency, source new balance, target amount and currency, exchange rate, and the fee

This endpoint is separate from transfers because the user is not sending money to anyone else. They are just changing the currency inside their own wallet

![Convert Currency](./screenshots/6_3-convert.png)

---

## Section 3: Transfers

These endpoints handle sending money to another user

### 3.1 Send a Transfer
Method: POST
Endpoint: /api/v1/transfers/
Access: Any logged in user
Requires Idempotency Key header

This endpoint sends money from the logged in users account to another users account. It accepts the recipient account number, the currency to send from, and the amount in minor units

The system finds the senders account for that currency, then finds the recipients account by account number. It blocks the transfer if the sender and the recipient are the same account, or if they belong to the same user. This is because the same user movement must go through the conversion endpoint instead

It calculates a one percent fee with a minimum of one cent, deducts the amount plus the fee from the sender, adds the converted amount to the receiver, and saves a transaction record of type TRANSFER

It returns a receipt with the transaction id, type, status, creation date, source amount and currency, source new balance, target amount and currency, exchange rate, and the fee

![Send a Transfer](./screenshots/4_2-bankTransferSuccess.png)

---

## Section 4: Cards

These endpoints handle virtual cards. A user can only have one active card at a time

### 4.1 Create a Card
Method: POST
Endpoint: /api/v1/card/create
Access: Any logged in user

This endpoint creates a card for the user. The amount to fund the card is passed as a query parameter, for example the URL ends with question mark amount equals fifteen. The request body must include the pin, which must be exactly four digits

The system requires the user to have a USD account. It also requires a minimum funding amount of ten dollars. It checks that the user does not already have an active card. It deducts the funding amount from the USD account, generates a sixteen digit card number that passes the Luhn algorithm check, generates a three digit CVV, hashes the pin, and encrypts the card number and CVV using AES 256 before saving them to the database

The cardholder name is taken from the users first and last name and converted to uppercase

On success, the endpoint returns the raw card number, the raw CVV, the expiry date, the last four digits, and the current balance

![Create a Card](./screenshots/7_2-createCard_main.png)

### 4.2 Get My Card
Method: GET
Endpoint: /api/v1/card/
Access: Any logged in user

This returns the active card for the logged in user. It shows the cardholder name, the last four digits, the expiry date, and the balance. It does not show the full card number or the CVV

If the user does not have an active card, it returns a not found error

![Get My Card](./screenshots/7_4-getCard.png)

### 4.3 Reveal Card Details
Method: GET
Endpoint: /api/v1/card/details
Access: Any logged in user

This is the endpoint the frontend calls when the user clicks the eye icon to see their full card. It decrypts the stored card number and CVV and returns them along with the cardholder name, expiry, and balance

This endpoint is only called when the user explicitly asks to view the card

![Card Details](./screenshots/7_3-cardDetails.png)

### 4.4 Top Up Card
Method: POST
Endpoint: /api/v1/card/credit
Access: Any logged in user
Requires Idempotency Key header

This endpoint loads money from the users USD account onto their card. It accepts the amount in minor units. The system finds the active card and the USD account and checks that the USD account has enough money, deducts the amount from the USD account, adds the amount to the card balance, and saves a transaction of type CARD CREDIT

It returns a receipt showing the card last four, the cardholder name, the new card balance, and the source wallet amount and new balance

### 4.5 Spend From Card
Method: POST
Endpoint: /api/v1/card/debit
Access: Any logged in user
Requires Idempotency Key header

This endpoint spends money from the card. It accepts the amount in minor units and the pin

The system finds the active card, verifies the pin using bcrypt, checks that the card has enough balance, deducts the amount from the card, and then adds the amount back to the users USD account. I did this on purpose so that money is not lost in the system. It also saves a transaction of type CARD DEBIT in the db

It returns a receipt showing the card last four, the cardholder name, the new card balance, and the settled wallet amount and new balance

![Spend From Card](./screenshots/7_5-debitCard.png)

### 4.6 Delete Card
Method: DELETE
Endpoint: /api/v1/card/
Access: Any logged in user

This soft deletes the users card. The system finds the active card, finds the USD account, and if the card has a balance, it refunds that balance to the USD account and saves a transaction of type CARD DELETION. Then it marks the card as inactive instead of deleting it from the database. This is so as to keep the transaction history intact

It returns a refund amount and a message


![Delete Card](./screenshots/7_6-cardDelete.png)


---

## Section 5: Transactions

These endpoints return the users transaction history. All of them support pagination using the page and size query parameters. The default page is zero and the default size is ten

### 5.1 Get My Transactions
Method: GET
Endpoint: /api/v1/transactions/
Access: Any logged in user

This returns all transactions for the logged in user, newest first. The response has a metadata block showing the total records, total pages, current page, page size, and whether there is a next or previous page. It also has a transactions list with each formatted transaction

![Get My Transactions](./screenshots/8_1-userPaginatedTransactions.png)

### 5.2 Get Account Transactions
Method: GET
Endpoint: /api/v1/transactions/a/{account_uid}
Access: Any logged in user

This returns the transactions for a specific account. Before running the query, the system checks that the account belongs to the logged in user. If it does not, it returns a not found error

The response follows the same paginated structure as above

![8_2-accountTransaction.png](./screenshots/8_1-userPaginatedTransactions.png)


### 5.3 Get Card Transactions
Method: GET
Endpoint: /api/v1/transactions/c/{card_uid}
Access: Any logged in user

This returns the transactions for a specific card. The system checks that the card belongs to the logged in user before returning the data.

The response follows the same paginated structure as above

---

## Notes

- The transaction types currently used in the system are TRANSFER, CONVERSION, CARD FUNDING, CARD CREDIT, CARD DEBIT, and CARD DELETION

- The status field for every transaction is currently COMPLETED, but the schema supports PENDING and FAILED for future use

- All money amounts in requests and responses are in minor units unless the response field name explicitly ends with an amount that is divided by one hundred, which is what the receipt formatting does in the backend

- The idempotency key must be unique per request. If the same key is used twice, the backend returns the original transaction instead of performing the action again

- Screenshots of the tested endpoints are in the docs/screenshots folder in the repository

