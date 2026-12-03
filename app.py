import streamlit as st
from datetime import datetime, timezone, timedelta
import uuid
import json

from accounts import accounts
from cryptography_utils import generate_keys, sign_transaction
from verification import verify_transaction
# Generate a key pair for this application session
if "private_key" not in st.session_state:
    private_key, public_key = generate_keys()

    st.session_state["private_key"] = private_key
    st.session_state["public_key"] = public_key
    # Keep track of previously processed transactions
if "processed_transaction_ids" not in st.session_state:
    st.session_state["processed_transaction_ids"] = set()
if "transaction_history" not in st.session_state:
    st.session_state["transaction_history"] = []

st.set_page_config(
    page_title="Secure Transaction Simulator",
    page_icon="🔐",
    layout="centered"
)

st.title("🔐 Secure Transaction Authentication Simulator")
st.write("Create and manage fictional banking transactions.")

st.divider()
st.header("Create New Transaction")

from accounts import accounts

with st.form("transaction_form"):
    sender = st.selectbox("Sender Name", list(accounts.keys()))
    recipient = st.selectbox("Recipient Name", list(accounts.keys()))
    amount = st.number_input(
        "Transaction Amount",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )
    currency = st.selectbox("Currency", ["PKR", "USD", "EUR"])

    submit = st.form_submit_button("Create Transaction")


if submit:
    if sender == recipient:
        st.error("Sender and recipient must be different.")

    elif amount <= 0:
        st.error("Amount must be greater than zero.")

    elif currency != accounts[sender]["currency"]:
        st.error("Transaction currency does not match account currency.")

    elif amount > accounts[sender]["balance"]:
        st.error("Insufficient balance!")

    else:
        transaction = {
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
            "currency": currency,
            "transaction_id": "TXN-" + uuid.uuid4().hex[:12].upper(),
             "timestamp": datetime.now(timezone.utc).isoformat()
   
        }

        # Convert transaction details into bytes
        transaction_data = json.dumps(
            transaction,
            sort_keys=True,
            separators=(",", ":")
        ).encode("utf-8")

        # Sign the transaction
        signature = sign_transaction(
            st.session_state["private_key"],
            transaction_data
        )

        # Verify the signature
        is_valid, message = verify_transaction(
            st.session_state["public_key"],
            transaction_data,
            signature
        )

        # Store transaction and signature
        transaction["signature"] = signature.hex()

        st.session_state["transaction"] = transaction
        st.session_state["verification_result"] = is_valid
        st.session_state["verification_message"] = message
        st.session_state["transaction_status"] = "Pending"

        st.success("Transaction created and digitally signed!")

if "transaction" in st.session_state:
    st.divider()
    st.header("Transaction Details")
    st.json(st.session_state["transaction"])
    if st.session_state["verification_result"]:
        st.success("Digital Signature: VALID")
    else:
        st.error("Digital Signature: INVALID")

    st.info(st.session_state["verification_message"]) 

st.divider()
st.header("Transaction Tampering Test")

if "transaction" in st.session_state:

    if st.button("Test Transaction Tampering"):

        # Get the original transaction without its signature
        original_transaction = {
            key: value
            for key, value in st.session_state["transaction"].items()
            if key != "signature"
        }

        # Change the transaction amount
        altered_transaction = original_transaction.copy()
        altered_transaction["amount"] += 1000

        # Convert altered transaction into bytes
        altered_data = json.dumps(
            altered_transaction,
            sort_keys=True,
            separators=(",", ":")
        ).encode("utf-8")

        # Retrieve the original signature
        original_signature = bytes.fromhex(
            st.session_state["transaction"]["signature"]
        )

        # Verify altered transaction using original signature
        tampering_result, tampering_message = verify_transaction(
            st.session_state["public_key"],
            altered_data,
            original_signature
        )

        if tampering_result:
            st.error("Unexpected result: altered transaction was accepted.")
        else:
            st.success("Tampering detected! Altered transaction rejected.")

        st.write("Original amount:", original_transaction["amount"])
        st.write("Altered amount:", altered_transaction["amount"])
        st.write("Verification result:", tampering_message)

st.divider()

st.divider()
st.header("Transaction Approval")

if "transaction" in st.session_state:

    status = st.session_state.get("transaction_status", "Pending")

    st.write("Current status:", status)

    if status == "Approved":
        st.success("This transaction has already been approved.")

    elif status == "Rejected":
        st.error("This transaction has already been rejected.")

    else:
        if st.button("Verify and Approve Transaction"):

            # Get the transaction first
            transaction = st.session_state["transaction"]

            # Recreate the original transaction data
            original_data = {
                key: value
                for key, value in transaction.items()
                if key != "signature"
            }

            transaction_bytes = json.dumps(
                original_data,
                sort_keys=True,
                separators=(",", ":")
            ).encode("utf-8")

            signature = bytes.fromhex(transaction["signature"])

            # Verify signature
            is_valid, message = verify_transaction(
                st.session_state["public_key"],
                transaction_bytes,
                signature
            )

            # Get transaction ID
            transaction_id = transaction["transaction_id"]

            # Check how old the transaction is
            transaction_time = datetime.fromisoformat(
                transaction["timestamp"]
            )

            current_time = datetime.now(timezone.utc)

            age_seconds = (
                current_time - transaction_time
            ).total_seconds()

            if not is_valid:
                st.session_state["transaction_status"] = "Rejected"
                st.error("Invalid signature. Transaction rejected.")

            elif transaction_id in st.session_state["processed_transaction_ids"]:
                st.session_state["transaction_status"] = "Rejected"
                st.error("Replay attack detected!")

            elif age_seconds > 300 or age_seconds < -30:
                st.session_state["transaction_status"] = "Rejected"
                st.error("Transaction expired or has an invalid future timestamp!")

            elif transaction["amount"] > accounts[transaction["sender"]]["balance"]:
                st.session_state["transaction_status"] = "Rejected"
                st.error("Insufficient balance.")

            else:
                accounts[transaction["sender"]]["balance"] -= transaction["amount"]
                accounts[transaction["recipient"]]["balance"] += transaction["amount"]

                st.session_state["processed_transaction_ids"].add(
                    transaction_id
                )

                st.session_state["transaction_status"] = "Approved"
                st.session_state["transaction_history"].append({
    "transaction_id": transaction_id,
    "sender": transaction["sender"],
    "recipient": transaction["recipient"],
    "amount": transaction["amount"],
    "currency": transaction["currency"],
    "timestamp": transaction["timestamp"],
    "status": "Approved"
})

                st.success("Transaction approved successfully!")

                st.write(
                    "Remaining balance:",
                    accounts[transaction["sender"]]["balance"],
                    transaction["currency"]
                )
if (
    st.session_state.get("transaction_status") == "Rejected"
    and "transaction" in st.session_state
):
    transaction = st.session_state["transaction"]

    existing_ids = [
        item["transaction_id"]
        for item in st.session_state["transaction_history"]
    ]

    if transaction["transaction_id"] not in existing_ids:
        st.session_state["transaction_history"].append({
            "transaction_id": transaction["transaction_id"],
            "sender": transaction["sender"],
            "recipient": transaction["recipient"],
            "amount": transaction["amount"],
            "currency": transaction["currency"],
            "timestamp": transaction["timestamp"],
            "status": "Rejected"
        })
    

st.divider()
st.header("Replay Attack Demonstration")

if (
    "transaction" in st.session_state
    and st.session_state.get("transaction_status") == "Approved"
):

    if st.button("Simulate Replay Attack"):

        transaction_id = st.session_state["transaction"]["transaction_id"]

        if transaction_id in st.session_state["processed_transaction_ids"]:
            st.error("Replay attack detected! Duplicate transaction rejected.")

            st.write("Transaction ID:", transaction_id)
            if "transaction" in st.session_state:
                st.write(
                    "Timestamp:",
                    st.session_state["transaction"]["timestamp"]
                )
            st.write(
                "Ali's current balance:",
                accounts["Ali"]["balance"],
                "PKR"
            )
        else:
            st.warning("Transaction has not been processed before.")
st.divider()
st.header("Transaction History")
if st.session_state["transaction_history"]:
    for index, item in enumerate(
        st.session_state["transaction_history"],
        start=1
    ):
        st.subheader(f"Transaction {index}")
        st.write("Transaction ID:", item["transaction_id"])
        st.write("Sender:", item["sender"])
        st.write("Recipient:", item["recipient"])
        st.write("Amount:", item["amount"], item["currency"])
        st.write("Status:", item["status"])
        st.write("Timestamp:", item["timestamp"])
        st.divider()
else:
    st.info("No transaction history available yet.")

st.divider()
st.header("Account Balances")

for name, details in accounts.items():
    st.write(
        f"{name}: {details['balance']} {details['currency']}"
    )
    st.divider()
st.header("Transaction Summary")

history = st.session_state["transaction_history"]

approved_count = sum(
    1 for item in history
    if item["status"] == "Approved"
)

rejected_count = sum(
    1 for item in history
    if item["status"] == "Rejected"
)

st.metric("Total Transactions", len(history))
st.metric("Approved Transactions", approved_count)
st.metric("Rejected Transactions", rejected_count)

st.divider()
st.header("Security Features")

security_features = [
    "Digital Signatures (Ed25519)",
    "Transaction Signature Verification",
    "Transaction Tampering Detection",
    "Replay Attack Protection",
    "Transaction Expiration Checks",
    "Insufficient Balance Validation",
    "Duplicate Transaction Prevention"
]

for feature in security_features:
    st.success("✓ " + feature)
    st.divider()
st.header("About This Project")

st.write(
    "Secure Transaction Authentication Simulator "
    "is an educational cryptography project."
)

st.subheader("Technologies Used")

technologies = [
    "Python 3.13",
    "Streamlit",
    "Cryptography Library",
    "Ed25519 Digital Signatures"
]

for technology in technologies:
    st.write("•", technology)

st.subheader("Project Objective")

st.write(
    "To demonstrate how cryptographic techniques "
    "can help authenticate transactions, detect tampering, "
    "and prevent replay attacks."
)
