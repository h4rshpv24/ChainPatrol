from classifier import classify
from trailer import create_trailer

data = b"Hello ChainPatrol"
trailer = create_trailer(3, 5, data)

scenarios = [
    ("Reliable recovery", trailer, data),
    ("Integrity failure", trailer, b"Modified data"),
    ("Incomplete recovery", trailer[:2], data),
    ("Ambiguous timing", None, data)
]

for name, recovered, payload in scenarios:
    result = classify(recovered, payload)
    print(f"{name}: {result}")

