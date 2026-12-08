from flask import Blueprint, flash, redirect, render_template, request, url_for
from .services import (
    BankingError, create_account, deposit, get_account, get_transactions,
    list_accounts, paise_to_rupees, transfer, withdraw,
)

bp = Blueprint("main", __name__)

@bp.app_template_filter("money")
def money_filter(paise):
    return paise_to_rupees(paise)

@bp.route("/")
def index():
    accounts = list_accounts()
    total_balance = sum(row["balance_paise"] for row in accounts)
    return render_template("index.html", accounts=accounts, total_balance=total_balance)

@bp.route("/accounts/new", methods=["GET", "POST"])
def new_account():
    if request.method == "POST":
        try:
            account_id = create_account(
                request.form.get("customer_name"),
                request.form.get("email"),
                request.form.get("opening_amount", "0"),
            )
            flash("Account created successfully.", "success")
            return redirect(url_for("main.account_detail", account_id=account_id))
        except BankingError as error:
            flash(str(error), "error")
    return render_template("new_account.html")

@bp.route("/accounts/<int:account_id>")
def account_detail(account_id):
    try:
        account = get_account(account_id)
        transactions = get_transactions(account_id)
        accounts = list_accounts()
        return render_template(
            "account.html", account=account, transactions=transactions,
            other_accounts=[a for a in accounts if a["id"] != account_id]
        )
    except BankingError as error:
        flash(str(error), "error")
        return redirect(url_for("main.index"))

@bp.route("/accounts/<int:account_id>/deposit", methods=["POST"])
def make_deposit(account_id):
    try:
        deposit(account_id, request.form.get("amount"), request.form.get("description", "Deposit"))
        flash("Deposit completed.", "success")
    except BankingError as error:
        flash(str(error), "error")
    return redirect(url_for("main.account_detail", account_id=account_id))

@bp.route("/accounts/<int:account_id>/withdraw", methods=["POST"])
def make_withdrawal(account_id):
    try:
        withdraw(account_id, request.form.get("amount"), request.form.get("description", "Withdrawal"))
        flash("Withdrawal completed.", "success")
    except BankingError as error:
        flash(str(error), "error")
    return redirect(url_for("main.account_detail", account_id=account_id))

@bp.route("/accounts/<int:account_id>/transfer", methods=["POST"])
def make_transfer(account_id):
    try:
        destination_id = int(request.form.get("to_account_id", ""))
        transfer(account_id, destination_id, request.form.get("amount"),
                 request.form.get("description", "Account transfer"))
        flash("Transfer completed successfully.", "success")
    except (BankingError, ValueError):
        flash("Transfer could not be completed. Check the destination account and amount.", "error")
    return redirect(url_for("main.account_detail", account_id=account_id))
