import hmac
import hashlib

SECRET_KEY = b"chainpatrol-lab-key"


def create_trailer(block_num, flow_id, data):

    metadata = bytes([block_num, flow_id])

    signature = hmac.new(
        SECRET_KEY,
        metadata + data,
        hashlib.sha256
    ).digest()[:2]

    return metadata + signature


def verify_trailer(trailer, data):

    if len(trailer) != 4:
        return False

    expected = create_trailer(
        trailer[0], trailer[1], data
    )

    return hmac.compare_digest(trailer, expected)


if __name__ == "__main__":

    data = b"Hello ChainPatrol"

    trailer = create_trailer(3, 5, data)

    print("BlockNum:", trailer[0])
    print("FlowID:", trailer[1])
    print("HMAC:", trailer[2:].hex())
    print("Trailer size:", len(trailer), "bytes")

    print("Original data:", verify_trailer(trailer, data))

    print("Modified data:", verify_trailer(
        trailer, b"Modified ChainPatrol"
    ))
