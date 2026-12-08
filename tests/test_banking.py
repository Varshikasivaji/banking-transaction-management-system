import pytest
from banking.services import (
    BankingError, create_account, deposit, get_account, get_transactions,
    transfer, withdraw,
)

def test_create_account_and_opening_transaction(app):
    with app.app_context():
        account_id = create_account("Asha Kumar", "asha@example.com", "100.50")
        account = get_account(account_id)
        assert account["balance_paise"] == 10050
        assert len(get_transactions(account_id)) == 1

def test_deposit_and_withdrawal(app):
    with app.app_context():
        account_id = create_account("Asha Kumar", "asha@example.com", "500")
        deposit(account_id, "200.25")
        withdraw(account_id, "100")
        assert get_account(account_id)["balance_paise"] == 60025

def test_prevent_overdraft(app):
    with app.app_context():
        account_id = create_account("Asha Kumar", "asha@example.com", "100")
        with pytest.raises(BankingError, match="Insufficient balance"):
            withdraw(account_id, "150")
        assert get_account(account_id)["balance_paise"] == 10000

def test_transfer_updates_both_accounts(app):
    with app.app_context():
        source = create_account("Asha Kumar", "asha@example.com", "500")
        destination = create_account("Ravi Kumar", "ravi@example.com", "100")
        transfer(source, destination, "125.50")
        assert get_account(source)["balance_paise"] == 37450
        assert get_account(destination)["balance_paise"] == 22550

def test_transfer_rejects_same_account(app):
    with app.app_context():
        account_id = create_account("Asha Kumar", "asha@example.com", "100")
        with pytest.raises(BankingError, match="different accounts"):
            transfer(account_id, account_id, "10")

def test_invalid_amount_is_rejected(app):
    with app.app_context():
        account_id = create_account("Asha Kumar", "asha@example.com", "100")
        with pytest.raises(BankingError):
            deposit(account_id, "-20")
        with pytest.raises(BankingError):
            deposit(account_id, "10.999")
        assert get_account(account_id)["balance_paise"] == 10000

def test_dashboard_and_account_pages(client):
    response = client.get("/")
    assert response.status_code == 200
    response = client.post("/accounts/new", data={
        "customer_name": "Meera Das",
        "email": "meera@example.com",
        "opening_amount": "250",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Meera Das" in response.data
