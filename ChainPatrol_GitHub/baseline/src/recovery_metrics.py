def calculate_ber(original, recovered):

    if len(original) != len(recovered):
        return None

    errors = sum(
        a != b for a, b in zip(original, recovered)
    )

    return errors / len(original) * 100


original = "00000011000001011000111110101001"

scenarios = {
    "Perfect recovery": original,
    "Single bit error": original[:-1] + "0",
    "Incomplete recovery": original[:16]
}

for name, recovered in scenarios.items():

    ber = calculate_ber(original, recovered)

    if ber is None:
        print(f"{name}: UNDECODABLE")
    else:
        print(f"{name}: BER = {ber:.3f}%")
