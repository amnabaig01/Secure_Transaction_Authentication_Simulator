
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey
)
from cryptography.hazmat.primitives import serialization


def generate_keys():
    # Generate a private key
    private_key = Ed25519PrivateKey.generate()

    # Derive the matching public key
    public_key = private_key.public_key()

    return private_key, public_key


def sign_transaction(private_key, transaction_data):
    # Sign the transaction data
    signature = private_key.sign(transaction_data)

    return signature


def verify_signature(public_key, transaction_data, signature):
    try:
        public_key.verify(signature, transaction_data)
        return True
    except Exception:
        return False



if __name__ == "__main__":
    private_key, public_key = generate_keys()

    original_message = b"Ali sends 5000 PKR to Sara"

    signature = sign_transaction(private_key, original_message)

    # Verify the original transaction
    original_result = verify_signature(
        public_key,
        original_message,
        signature
    )

    print("Original transaction verification:", original_result)

    # Simulate an altered transaction
    altered_message = b"Ali sends 15000 PKR to Sara"

    altered_result = verify_signature(
        public_key,
        altered_message,
        signature
    )

    print("Altered transaction verification:", altered_result)

