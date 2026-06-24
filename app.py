"""Flask web front end for the loan amortisation calculator.

Reuses the calculation logic from amort.py and serves a single-page
form + results view (summary, schedule table, annual summary, chart).

Run with:  python app.py   then open http://127.0.0.1:5000
"""

from flask import Flask, render_template, request

from amort import build_schedule

app = Flask(__name__)


def calculate(principal, annual_rate, years, overpayment):
    """Run the amortisation and return a dict of everything the page needs."""
    months = years * 12
    monthly_rate = (annual_rate / 100) / 12

    # Standard amortising payment based on the original term.
    if monthly_rate == 0:
        payment = principal / months
    else:
        payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** -months)

    rows = build_schedule(principal, monthly_rate, payment, overpayment)

    total_paid = sum(r["payment"] for r in rows)
    total_interest = sum(r["interest"] for r in rows)

    return {
        "rows": rows,
        "annual": annual_summary(rows),
        "payment": payment,
        "overpayment": overpayment,
        "monthly_with_over": payment + overpayment,
        "term_months": len(rows),
        "term_years": len(rows) // 12,
        "term_rem_months": len(rows) % 12,
        "total_paid": total_paid,
        "total_interest": total_interest,
        # Chart data (JSON-serialisable lists).
        "chart_labels": [r["month"] for r in rows],
        "chart_balance": [round(r["balance"], 2) for r in rows],
    }


def annual_summary(rows):
    """Return a list of per-year interest/principal/balance summary rows."""
    summary = []
    year = 0
    interest_sum = principal_sum = 0.0
    for r in rows:
        interest_sum += r["interest"]
        principal_sum += r["principal"]
        if r["month"] % 12 == 0 or r is rows[-1]:
            year += 1
            summary.append(
                {
                    "year": year,
                    "interest": interest_sum,
                    "principal": principal_sum,
                    "balance": r["balance"],
                }
            )
            interest_sum = principal_sum = 0.0
    return summary


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    # Keep the submitted values so the form stays populated.
    form = {
        "principal": "",
        "annual_rate": "",
        "years": "",
        "overpayment": "0",
    }

    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in form}
        try:
            principal = parse_money(form["principal"])
            annual_rate = parse_money(form["annual_rate"], allow_zero=True)
            years = int(form["years"])
            overpayment = parse_money(form["overpayment"], allow_zero=True)

            if principal <= 0:
                raise ValueError("Loan amount must be greater than zero.")
            if years <= 0:
                raise ValueError("Loan term must be a whole number of years.")
            if annual_rate < 0 or overpayment < 0:
                raise ValueError("Rates and overpayments cannot be negative.")

            result = calculate(principal, annual_rate, years, overpayment)
        except (ValueError, ZeroDivisionError) as exc:
            error = str(exc) or "Please check your inputs and try again."

    return render_template("index.html", result=result, error=error, form=form)


def parse_money(text, allow_zero=False):
    """Parse a user-entered amount, tolerating commas and £ signs."""
    value = float(text.replace(",", "").replace("£", "").strip())
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError("Please enter a number greater than zero.")
    return value


if __name__ == "__main__":
    app.run(debug=True)
