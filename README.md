# LedgerLite — Banking Transaction Management System

A beginner-friendly **Flask + SQLite** portfolio project that simulates common banking operations. It demonstrates application development, Python programming, relational database fundamentals, transaction processing, validation, and automated testing.

> **Important:** This is an educational demonstration only. It is not a real banking system and must never be used to store real customer information, process real money, or connect to live banking services.

## Features

- Create customer demo accounts with unique generated account numbers
- Optional opening balance
- Deposit and withdrawal operations
- Transfer funds between two demo accounts
- Prevent negative balances and overdrafts
- Store a transaction ledger with unique references and timestamps
- View account balances and transaction history
- Validate customer details and monetary input
- Use SQLite transactions so a transfer's debit and credit succeed or fail together
- Automated tests with pytest

## Technology stack

- Python 3
- Flask
- SQLite
- HTML and CSS
- pytest

## Project structure

```text
banking-transaction-management-system/
├── app.py
├── banking/
│   ├── __init__.py
│   ├── db.py
│   ├── services.py
│   ├── routes.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── new_account.html
│   │   └── account.html
│   └── static/
│       └── style.css
├── tests/
│   ├── conftest.py
│   └── test_banking.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 1. Requirements

Install Python 3.10 or later. Check the installation:

```bash
python --version
```

## 2. Setup

Open a terminal in the project folder.

### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 3. Run the application

```bash
python app.py
```

Open this address in your browser:

```text
http://127.0.0.1:5000
```

The SQLite database is automatically created under the `instance/` folder the first time the app runs.

## 4. Try the application

1. Select **Open account**.
2. Create a demo account, for example:
   - Name: Asha Kumar
   - Email: asha@example.com
   - Opening balance: 1000.00
3. Create a second demo account to test transfers.
4. Open an account and test deposit, withdrawal, and transfer.
5. Try withdrawing more than the available balance. The application should reject the transaction.
6. Review the transaction history and confirm the balances.

Use fictional names and email addresses only.

## 5. Run automated tests

In the activated virtual environment:

```bash
python -m pytest -v
```

The tests cover account creation, opening balances, deposits, withdrawals, overdraft prevention, transfers, same-account transfer rejection, invalid amounts, and key web pages.

## 6. Core implementation concepts

### Money stored as paise

The app stores monetary values as integer paise rather than floating-point numbers. For example, ₹125.50 is stored as `12550`. This avoids common floating-point precision errors in financial calculations.

### SQL parameterization

Database queries use placeholders (`?`) and parameter values rather than joining user input into SQL strings. This helps protect against SQL injection.

### Atomic transfers

A transfer runs inside a SQLite transaction. The source account is debited, the destination account is credited, and both ledger entries are recorded before commit. If a business-rule or database error occurs, the operation is rolled back.

### Business-rule validation

The service layer checks for invalid amounts, missing accounts, same-account transfers, and insufficient funds. Routes display safe error messages to the user.

## 7. Manual test checklist

| Scenario | Expected result |
|---|---|
| Create account with valid details | Account created |
| Create account with invalid email | Validation message |
| Deposit a positive amount | Balance increases |
| Withdraw within balance | Balance decreases |
| Withdraw above balance | Rejected; balance unchanged |
| Transfer between two accounts | Both balances update |
| Transfer to same account | Rejected |
| Enter negative or 3-decimal amount | Rejected |
| Open unknown account URL | Redirect to dashboard with message |

## 8. GitHub upload instructions

Create a new **public** repository on GitHub named:

`banking-transaction-management-system`

Do not initialize it with a README if you are uploading this existing project.

In the terminal, from the project root:

```bash
git init
git add .
git commit -m "Build Flask banking transaction management system"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/banking-transaction-management-system.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

Before pushing, check that `.venv/`, `instance/`, `.env`, and any real customer data are not included.

## 9. Suggested future improvements

- Add user authentication and role-based access control
- Add CSRF protection and secure session configuration
- Add pagination and search for transaction history
- Add CSV statement export
- Add audit logging and structured application logs
- Add API endpoints and API tests
- Add database migrations
- Add CI workflow to run tests automatically on GitHub

These are future enhancements, not features currently implemented.

## Resume bullet (use after you have built, run, and tested it)

**Banking Transaction Management System | Python, Flask, SQLite**
- Developed a Flask web application to manage customer demo accounts, deposits, withdrawals, and inter-account transfers using a relational SQLite database.
- Implemented input validation, parameterized SQL queries, integer-based currency handling, and atomic database transactions to maintain balance consistency and prevent overdrafts.
- Wrote pytest test cases covering transaction workflows, invalid inputs, and business-rule validation.

Only list features you have personally run and can explain in an interview.
