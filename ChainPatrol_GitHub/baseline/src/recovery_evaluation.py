from trailer import create_trailer
from verification import BlockVerifier

data = b"ChainPatrol test"
original = create_trailer(1, 5, data)

scenarios = [
    ("Perfect recovery", original, data),
    ("Corrupted integrity field",
     original[:-1] + bytes([original[-1] ^ 1]), data),
    ("Incomplete recovery", original[:2], data),
    ("Failed recovery", None, data),
    ("Modified payload", original, b"Modified")
]

print("=== SIMULATED RECOVERY EVALUATION ===")

for name, trailer, payload in scenarios:
    verifier = BlockVerifier(5)
    status = verifier.verify(trailer, payload)
    print(f"{name}: {status} | {verifier.reason}")
