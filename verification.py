
from cryptography_utils import verify_signature


def verify_transaction(public_key, transaction_data, signature):
    """
    Verify the digital signature of a transaction.
    """

    is_valid = verify_signature(
        public_key,
        transaction_data,
        signature
    )

    if is_valid:
        return True, "Transaction signature is valid."

    return False, "Transaction signature is invalid."


if __name__ == "__main__":
    print("Transaction verification module is ready!")
