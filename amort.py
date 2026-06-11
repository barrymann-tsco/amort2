"""Loan amortisation calculator (GBP).

Prompts for the loan details, shows a month-by-month amortisation table
with optional overpayments, an annual summary, and an optional CSV export.
"""

import csv


def get_float(prompt, allow_zero=False):
    """Ask the user for a number, repeating until they give a valid one."""
    while True:
        try:
            value = float(input(prompt).replace(",", "").replace("£", "").strip())
            if value < 0 or (value == 0 and not allow_zero):
                print("Please enter a number greater than zero.")
                continue
            return value
        except ValueError:
            print("That's not a valid number, try again.")


def get_int(prompt):
    """Ask the user for a positive whole number."""
    while True:
        try:
            value = int(input(prompt).strip())
            if value <= 0:
                print("Please enter a whole number greater than zero.")
                continue
            return value
        except ValueError:
            print("That's not a valid whole number, try again.")


def get_yes_no(prompt):
    """Ask a yes/no question, returning True for yes."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no", ""):
            return False
        print("Please answer y or n.")


def build_schedule(principal, monthly_rate, payment, overpayment):
    """Return a list of monthly rows, paying down until the balance clears."""
    rows = []
    balance = principal
    month = 0

    while balance > 0.005:
        month += 1
        interest = balance * monthly_rate
        # Don't pay more than what's actually owed on the final month.
        this_payment = min(payment + overpayment, balance + interest)
        principal_paid = this_payment - interest
        balance -= principal_paid
        if balance < 0.005:
            balance = 0.0

        rows.append(
            {
                "month": month,
                "payment": this_payment,
                "interest": interest,
                "principal": principal_paid,
                "balance": balance,
            }
        )

        # Safety valve: stop if the loan can never be repaid.
        if month > 1200:
            print("\n! Payment is too small to ever clear the balance — stopping.")
            break

    return rows


def print_table(rows):
    """Print the full month-by-month amortisation table."""
    header = (
        f"{'Month':>5} | {'Payment':>12} | {'Interest':>12} | "
        f"{'Principal':>12} | {'Balance':>14}"
    )
    print("\n" + header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['month']:>5} | £{r['payment']:>10,.2f} | £{r['interest']:>10,.2f} | "
            f"£{r['principal']:>10,.2f} | £{r['balance']:>12,.2f}"
        )


def print_annual_summary(rows):
    """Print a per-year summary of interest and principal paid."""
    header = f"{'Year':>4} | {'Interest paid':>14} | {'Principal paid':>15} | {'Balance':>14}"
    print("\nAnnual summary")
    print(header)
    print("-" * len(header))

    year = 0
    interest_sum = principal_sum = 0.0
    for r in rows:
        interest_sum += r["interest"]
        principal_sum += r["principal"]
        if r["month"] % 12 == 0 or r is rows[-1]:
            year += 1
            print(
                f"{year:>4} | £{interest_sum:>12,.2f} | £{principal_sum:>13,.2f} | "
                f"£{r['balance']:>12,.2f}"
            )
            interest_sum = principal_sum = 0.0


def export_csv(rows, filename="amortisation.csv"):
    """Write the schedule to a CSV file."""
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["month", "payment", "interest", "principal", "balance"]
        )
        writer.writeheader()
        for r in rows:
            writer.writerow({k: round(v, 2) for k, v in r.items()})
    print(f"\nSaved {len(rows)} rows to {filename}")


def main():
    print("=== Loan Amortisation Calculator (GBP) ===\n")

    principal = get_float("Loan amount (£): ")
    annual_rate = get_float("Annual interest rate (%): ", allow_zero=True)
    years = get_int("Loan term (whole years): ")
    overpayment = get_float(
        "Optional extra monthly overpayment (£, 0 for none): ", allow_zero=True
    )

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

    print(f"\nScheduled monthly payment: £{payment:,.2f}")
    if overpayment:
        print(f"With overpayment:          £{payment + overpayment:,.2f}")
    print(f"Loan cleared in:           {len(rows)} months "
          f"({len(rows) // 12}y {len(rows) % 12}m)")
    print(f"Total repaid:              £{total_paid:,.2f}")
    print(f"Total interest:            £{total_interest:,.2f}")

    print_table(rows)
    print_annual_summary(rows)

    if get_yes_no("\nExport this schedule to CSV? (y/n): "):
        export_csv(rows)


if __name__ == "__main__":
    main()
