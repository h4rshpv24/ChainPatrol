from trailer import create_trailer, verify_trailer


def classify(trailer, data):

    if trailer is None or len(trailer) != 4:
        return "UNDECODABLE"

    if not verify_trailer(trailer, data):
        return "ATTACKED"

    return "RECOVERED"


data = b"Hello ChainPatrol"
trailer = create_trailer(3, 5, data)

print("Normal case:", classify(trailer, data))

print("Modified data:", classify(
    trailer, b"Modified ChainPatrol"
))

print("Missing trailer:", classify(None, data))
