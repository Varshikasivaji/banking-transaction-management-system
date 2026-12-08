import re
import secrets
import sqlite3
from .db import get_db

class BankingError(Exception):
    """Expected business-rule error safe to show to the user."""

def amount_to_paise(raw_amount):
    """Convert a rupee amount to integer paise without floating-point rounding."""
    try:
        value = str(raw_amount).strip()
        if not re.fullmatch(r"(?:0|[1-9]\d{0,8})(?:\.\d{1,2})?", value):
            raise ValueError
        rupees, _, paise = value.partition(".")
        return int(rupees) * 100 + int((paise + "00")[:2])
    except (ValueError, TypeError):
        raise BankingError("Enter a valid amount (up to 2 decimal places).")

def paise_to_rupees(paise):
    return f"₹{paise // 100:,.0f}.{paise % 100:02d}"

def _new_reference():
    return "TXN" + secrets.token_hex(5).upper()

def _account_number():
    return "CITI" + secrets.token_hex(4).upper()

def list_accounts():
    return get_db().execute(
        "SELECT * FROM accounts ORDER BY created_at DESC, id DESC"
    ).fetchall()

def get_account(account_id):
    account = get_db().execute(
        "SELECT * FROM accounts WHERE id = ?", (account_id,)
    ).fetchone()
    if account is None:
        raise BankingError("Account not found.")
    return account

def create_account(customer_name, email, opening_amount="0"):
    name = (customer_name or "").strip()
    email = (email or "").strip()
    if len(name) < 2 or len(name) > 80:
        raise BankingError("Customer name must contain 2–80 characters.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 120:
        raise BankingError("Enter a valid email address.")
    amount = amount_to_paise(opening_amount)
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        account_number = _account_number()
        cursor = db.execute(
            """INSERT INTO accounts(account_number, customer_name, email, balance_paise)
               VALUES (?, ?, ?, ?)""",
            (account_number, name, email, amount),
        )
        account_id = cursor.lastrowid
        if amount > 0:
            db.execute(
                """INSERT INTO transactions
                   (reference, transaction_type, account_id, amount_paise, description)
                   VALUES (?, 'OPENING', ?, ?, ?)""",
                (_new_reference(), account_id, amount, "Opening balance"),
            )
        db.commit()
        return account_id
    except sqlite3.Error:
        db.rollback()
        raise BankingError("Could not create the account. Please try again.")

def _record_transaction(db, txn_type, account_id, amount, description, related_id=None):
    db.execute(
        """INSERT INTO transactions
           (reference, transaction_type, account_id, related_account_id, amount_paise, description)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (_new_reference(), txn_type, account_id, related_id, amount, description),
    )

def deposit(account_id, raw_amount, description="Cash deposit"):
    amount = amount_to_paise(raw_amount)
    if amount <= 0:
        raise BankingError("Amount must be greater than zero.")
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        get_account(account_id)
        db.execute(
            "UPDATE accounts SET balance_paise = balance_paise + ? WHERE id = ?",
            (amount, account_id),
        )
        _record_transaction(db, "DEPOSIT", account_id, amount, (description or "Deposit")[:120])
        db.commit()
    except BankingError:
        db.rollback()
        raise
    except sqlite3.Error:
        db.rollback()
        raise BankingError("Deposit could not be completed.")

def withdraw(account_id, raw_amount, description="Cash withdrawal"):
    amount = amount_to_paise(raw_amount)
    if amount <= 0:
        raise BankingError("Amount must be greater than zero.")
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        account = get_account(account_id)
        if account["balance_paise"] < amount:
            raise BankingError("Insufficient balance. Withdrawal was not processed.")
        db.execute(
            "UPDATE accounts SET balance_paise = balance_paise - ? WHERE id = ?",
            (amount, account_id),
        )
        _record_transaction(db, "WITHDRAWAL", account_id, amount, (description or "Withdrawal")[:120])
        db.commit()
    except BankingError:
        db.rollback()
        raise
    except sqlite3.Error:
        db.rollback()
        raise BankingError("Withdrawal could not be completed.")

def transfer(from_id, to_id, raw_amount, description="Account transfer"):
    if from_id == to_id:
        raise BankingError("Choose two different accounts for a transfer.")
    amount = amount_to_paise(raw_amount)
    if amount <= 0:
        raise BankingError("Amount must be greater than zero.")
    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")
        source = get_account(from_id)
        get_account(to_id)
        if source["balance_paise"] < amount:
            raise BankingError("Insufficient balance. Transfer was not processed.")
        db.execute(
            "UPDATE accounts SET balance_paise = balance_paise - ? WHERE id = ?",
            (amount, from_id),
        )
        db.execute(
            "UPDATE accounts SET balance_paise = balance_paise + ? WHERE id = ?",
            (amount, to_id),
        )
        memo = (description or "Account transfer")[:120]
        _record_transaction(db, "TRANSFER_OUT", from_id, amount, memo, to_id)
        _record_transaction(db, "TRANSFER_IN", to_id, amount, memo, from_id)
        db.commit()
    except BankingError:
        db.rollback()
        raise
    except sqlite3.Error:
        db.rollback()
        raise BankingError("Transfer could not be completed. No balance was changed.")

def get_transactions(account_id):
    get_account(account_id)
    return get_db().execute(
        """SELECT t.*, a.account_number AS related_account_number
           FROM transactions t
           LEFT JOIN accounts a ON a.id = t.related_account_id
           WHERE t.account_id = ?
           ORDER BY t.created_at DESC, t.id DESC""",
        (account_id,),
    ).fetchall()
