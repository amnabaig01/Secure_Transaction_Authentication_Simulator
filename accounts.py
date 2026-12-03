
# Fictional bank accounts for the simulator

accounts = {
    "Ali": {
        "balance": 10000,
        "currency": "PKR"
    },
    "Sara": {
        "balance": 15000,
        "currency": "PKR"
    },
    "Ahmed": {
        "balance": 20000,
        "currency": "PKR"
    }
}


def display_accounts():
    print("===== FICTIONAL BANK ACCOUNTS =====")

    for name, details in accounts.items():
        print(
            f"{name}: "
            f"{details['balance']} {details['currency']}"
        )


if __name__ == "__main__":
    display_accounts()
