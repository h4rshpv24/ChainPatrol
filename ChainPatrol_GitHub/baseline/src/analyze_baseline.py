import csv
import statistics

with open("logs/baseline_100_packets.csv") as file:
    rows = list(csv.DictReader(file))

delays = [
    float(row["ipd_ms"])
    for row in rows
    if row["ipd_ms"]
]

if not delays:
    raise SystemExit("No timing measurements found.")

expected_packets = 100
baseline = 100

print("=== BASELINE PERFORMANCE ===")

print(f"Packets received: {len(rows)}")
print(f"IPD measurements: {len(delays)}")

print(f"Delivery rate: {len(rows)/expected_packets*100:.2f}%")

print(f"Mean IPD: {statistics.mean(delays):.2f} ms")
print(f"Median IPD: {statistics.median(delays):.2f} ms")
print(f"Minimum IPD: {min(delays):.2f} ms")
print(f"Maximum IPD: {max(delays):.2f} ms")

print(f"Standard deviation: {statistics.pstdev(delays):.2f} ms")

error = statistics.mean(
    abs(delay - baseline) for delay in delays
)

print(f"Mean absolute timing error: {error:.2f} ms")
