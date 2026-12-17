import socket
import time

sender = socket.socket(
    socket.AF_INET, socket.SOCK_DGRAM
)

for i in range(100):
    message = f"Packet {i + 1}"

    sender.sendto(
        message.encode(),
        ("127.0.0.1", 5001)
    )

    print(f"Sent: {message}")
    time.sleep(0.1)

sender.close()
