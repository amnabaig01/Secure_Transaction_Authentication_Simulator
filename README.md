# Secure Transaction Authentication Simulator

## 1. Project Overview
The Secure Transaction Authentication Simulator is an educational cryptography project developed using Python and Streamlit.

It demonstrates how cryptographic techniques can help authenticate financial transactions, detect tampering, and prevent replay attacks.

## 2. Technologies Used
- Python 3.13
- Streamlit
- Cryptography Library
- Ed25519 Digital Signatures

## 3. Main Features
- Digital signature generation and verification
- Transaction tampering detection
- Replay attack protection
- Transaction expiration checks
- Insufficient balance validation
- Sender and recipient validation
- Account balance updates
- Transaction history
- Transaction summary
- Security testing checklist

## 4. Project Files
- `app.py` – Main Streamlit application
- `accounts.py` – Fictional bank accounts
- `cryptography_utils.py` – Cryptographic functions
- `verification.py` – Transaction verification
- `security_test_checklist.py` – Security testing checklist

## 5. How to Run the Project

Open PowerShell in the project folder and execute:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address displayed in the terminal.

## 6. Security Testing
The project includes eight security tests covering digital signatures, tampering, replay attacks, expiration, validation, balance updates, and transaction history.

All eight checklist items were marked as passed during manual testing.

## 7. Disclaimer
This project is an educational simulator and is not intended for real financial transactions.