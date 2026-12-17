import statistics

target = 100

delays = [
    103.51, 101.39, 124.18,
    100.84, 108.69, 109.70,
    159.52, 108.35, 120.07
]

print("Target IPD:", target, "ms")
print("Average IPD:", round(statistics.mean(delays), 2), "ms")
print("Minimum IPD:", min(delays), "ms")
print("Maximum IPD:", max(delays), "ms")

print("Standard deviation:",
      round(statistics.pstdev(delays), 2), "ms")

for i, delay in enumerate(delays, start=2):
    deviation = abs(delay - target)

    print(f"Packet {i}: deviation = {deviation:.2f} ms")
