import socket
import time
import csv

receiver = socket.socket(
    socket.AF_INET, socket.SOCK_DGRAM
)

receiver.bind(("127.0.0.1", 5000))

previous_time = None
packet_number = 0

print("Receiver is listening...")

with open("logs/packet_timing.csv", "w") as file:

    writer = csv.writer(file)

    writer.writerow([
        "packet_number",
        "arrival_time",
        "ipd_ms",
        "payload_bytes"
    ])

    try:
        while True:

            data, address = receiver.recvfrom(1024)

            current_time = time.monotonic()
            packet_number += 1

            ipd = None

            if previous_time is not None:
                ipd = (current_time - previous_time) * 1000

                print(
                    f"Packet {packet_number} | "
                    f"IPD: {ipd:.2f} ms"
                )
            else:
                print(f"Packet {packet_number} | First packet")

            writer.writerow([
                packet_number,
                current_time,
                ipd,
                len(data)
            ])

            file.flush()

            previous_time = current_time

    except KeyboardInterrupt:
        print("\nExperiment completed.")

    finally:
        receiver.close()
