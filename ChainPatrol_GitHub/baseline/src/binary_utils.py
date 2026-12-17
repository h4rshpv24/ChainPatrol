def bytes_to_bits(data):
    return ''.join(f'{byte:08b}' for byte in data)


def bits_to_bytes(bits):
    if len(bits) != 32:
        return None

    if any(bit not in '01' for bit in bits):
        return None

    return bytes(
        int(bits[i:i+8], 2)
        for i in range(0, len(bits), 8)
    )


if __name__ == "__main__":
    from trailer import create_trailer

    trailer = create_trailer(
        1, 5, b"ChainPatrol test"
    )

    bits = bytes_to_bits(trailer)
    recovered = bits_to_bytes(bits)

    print("Original:", trailer.hex())
    print("Binary:", bits)
    print("Bit count:", len(bits))
    print("Recovered:", recovered.hex())
    print("Match:", trailer == recovered)
