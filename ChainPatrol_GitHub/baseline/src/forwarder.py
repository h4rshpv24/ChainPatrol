import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

sock.bind(("127.0.0.1", 5001))

receiver = ("127.0.0.1", 5000)

print("Forwarder is running...")

while True:
    data, addr = sock.recvfrom(1024)

    sock.sendto(data, receiver)

    print(f"Forwarded: {data.decode()}")
