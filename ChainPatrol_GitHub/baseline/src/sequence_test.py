from trailer import create_trailer, verify_trailer


def check_block(trailer, data, expected_block, expected_flow):

    if trailer is None or len(trailer) != 4:
        return "UNDECODABLE"

    if not verify_trailer(trailer, data):
        return "ATTACKED"

    if trailer[1] != expected_flow:
        return "WRONG FLOW"

    if trailer[0] != expected_block:
        return "UNEXPECTED BLOCK"

    return "RECOVERED"


data = b"Hello ChainPatrol"
trailer = create_trailer(3, 5, data)

print("Correct block:", check_block(trailer, data, 3, 5))

print("Repeated block:", check_block(trailer, data, 4, 5))

print("Wrong flow:", check_block(trailer, data, 3, 6))
