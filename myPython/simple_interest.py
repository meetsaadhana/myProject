import winsound

try:
    principal = float(input("Enter principal amount: "))
    annual_rate = float(input("Enter annual interest rate (%): "))
    time_years = float(input("Enter time in years: "))
except ValueError:
    print("Please enter valid numbers.")
else:
    simple_interest = principal * annual_rate * time_years / 100
    total_amount = principal + simple_interest
    print(f"Principal: {principal:.2f}")
    print(f"Simple interest: {simple_interest:.2f}")
    print(f"Total amount: {total_amount:.2f}")
    winsound.Beep(5000, 5000)
