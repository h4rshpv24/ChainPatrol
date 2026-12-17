import hmac
import hashlib

SECRET_KEY = b"chainpatrol-lab-key"

def generate_mac(data):
    return hmac.new(
        SECRET_KEY,
        data,
        hashlib.sha256
    ).digest()

def verify_mac(data, received_mac):
    expected_mac = generate_mac(data)

    return hmac.compare_digest(
        expected_mac,
        received_mac
    )

if __name__ == "__main__":
    original = b"Hello ChainPatrol"
    modified = b"Modified ChainPatrol"

    mac = generate_mac(original)

    print("Original message:", original)
    print("HMAC:", mac.hex())

    print("Original verification:",
          verify_mac(original, mac))

    print("Modified verification:",
          verify_mac(modified, mac))
