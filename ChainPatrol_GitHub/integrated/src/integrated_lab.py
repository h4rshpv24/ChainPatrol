"""ChainPatrol fixed-packet UDP integrity teaching lab; localhost only.

Uses the existing four-byte trailer and BlockVerifier. Test scenarios are
limited to predefined demonstration packets and local forwarding faults.
"""
import argparse
import csv
import json
import multiprocessing as mp
import os
import platform
import socket
import sys
import time
from pathlib import Path

from binary_utils import bytes_to_bits, bits_to_bytes
from trailer import create_trailer
from verification import BlockVerifier

HOST = "127.0.0.1"
BASELINE_MS = 100.0
AMPLITUDE_MS = 20.0
TOLERANCE_MS = 12.0
FLOW_ID = 5
PACKETS_PER_BLOCK = 33  # Anchor + 32 measured intervals
SCENARIOS = {
    "normal": ("normal", "honest", 1),
    "watermark": ("watermark", "honest", 2),
    "watermark_repeat": ("watermark", "honest", 2),
    "modified_payload": ("watermark", "modified_payload", 1),
    "timing_disturbance": ("watermark", "timing_disturbance", 1),
}
EXPECTED = {
    "normal": ["NORMAL"],
    "watermark": ["RECOVERED", "RECOVERED"],
    "watermark_repeat": ["RECOVERED", "RECOVERED"],
    "modified_payload": ["ATTACKED"],
    "timing_disturbance": ["UNDECODABLE"],
}


def block_payloads(block_index):
    """Public synthetic packets, identical in both transmission modes."""
    start = (block_index - 1) * PACKETS_PER_BLOCK + 1
    return [f"Packet {i:03d}".encode("ascii")
            for i in range(start, start + PACKETS_PER_BLOCK)]


def authenticated_bytes(payloads):
    """Length-prefix each datagram before authenticating the block."""
    return b"".join(len(p).to_bytes(2, "big") + p for p in payloads)


def decode_interval(ms):
    """Accept only intervals within one of the two disjoint timing bands."""
    if abs(ms - (BASELINE_MS - AMPLITUDE_MS)) <= TOLERANCE_MS:
        return "0"
    if abs(ms - (BASELINE_MS + AMPLITUDE_MS)) <= TOLERANCE_MS:
        return "1"
    return None


def check_block(verifier, mode, payloads, bits):
    """Classify using only received bytes, received timing and configured state."""
    if len(payloads) != PACKETS_PER_BLOCK:
        return {"state": "ATTACKED", "reason": "Incomplete block structure",
                "decoded_trailer": None, "block_num": None, "flow_id": None,
                "tag_hex": None}
    if mode == "normal":
        return {"state": "NORMAL", "reason": "Timing measured; no trailer expected",
                "decoded_trailer": None, "block_num": None, "flow_id": None,
                "tag_hex": None}
    trailer = bits_to_bytes("".join(b if b is not None else "?" for b in bits))
    state = verifier.verify(trailer, authenticated_bytes(payloads))
    return {
        "state": state, "reason": verifier.reason,
        "decoded_trailer": trailer.hex() if trailer is not None else None,
        "block_num": trailer[0] if trailer is not None else None,
        "flow_id": trailer[1] if trailer is not None else None,
        "tag_hex": trailer[2:].hex() if trailer is not None else None,
    }


def write_rows(path, fields, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def receiver(port_queue, ready, path, mode, blocks):
    verifier = BlockVerifier(FLOW_ID)
    rows, summaries = [], []
    previous = None
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((HOST, 0))
        sock.settimeout(2.0)
        port_queue.put(sock.getsockname()[1])
        ready.set()
        for block in range(1, blocks + 1):
            payloads, bits = [], []
            for position in range(PACKETS_PER_BLOCK):
                try:
                    data, _ = sock.recvfrom(1024)
                except socket.timeout:
                    break
                timestamp = time.monotonic_ns()
                ipd = (timestamp - previous) / 1e6 if previous is not None else None
                previous = timestamp
                bit = decode_interval(ipd) if mode == "watermark" and position else None
                payloads.append(data)
                if position:
                    bits.append(bit)
                rows.append({
                    "packet_number": len(rows) + 1, "block_index": block,
                    "position": position, "arrival_ns": timestamp,
                    "measured_ipd_ms": f"{ipd:.6f}" if ipd is not None else "",
                    "decoded_bit": bit if bit is not None else "",
                    "payload_hex": data.hex(), "payload_bytes": len(data),
                })
            result = check_block(verifier, mode, payloads, bits)
            result.update(block_index=block, packets=len(payloads),
                          expected_block_after=verifier.tracker.expected_block,
                          undecodable_intervals=sum(b is None for b in bits)
                          if mode == "watermark" else None)
            summaries.append(result)
            if len(payloads) != PACKETS_PER_BLOCK:
                break
    fields = ["packet_number", "block_index", "position", "arrival_ns",
              "measured_ipd_ms", "decoded_bit", "payload_hex", "payload_bytes"]
    write_rows(path / "receiver.csv", fields, rows)
    (path / "receiver_blocks.json").write_text(json.dumps(summaries, indent=2) + "\n")


def forwarder(port_queue, ready, receiver_port, path, fault, total):
    rows = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((HOST, 0))
        sock.settimeout(3.0)
        port_queue.put(sock.getsockname()[1])
        ready.set()
        for n in range(1, total + 1):
            try:
                data, _ = sock.recvfrom(1024)
            except socket.timeout:
                break
            ingress = time.monotonic_ns()
            action = "forward unchanged"
            if fault == "modified_payload" and n == 10:
                data = data[:-1] + b"X"
                action = "fixed sample payload altered"
            elif fault == "timing_disturbance" and n == 10:
                time.sleep(0.020)
                action = "fixed 20 ms test disturbance"
            sock.sendto(data, (HOST, receiver_port))
            rows.append({"packet_number": n, "ingress_ns": ingress,
                         "forwarded_ns": time.monotonic_ns(), "action": action})
    write_rows(path / "forwarder.csv",
               ["packet_number", "ingress_ns", "forwarded_ns", "action"], rows)


def sender(forwarder_port, path, mode, blocks):
    rows = []
    previous = None
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        for block in range(1, blocks + 1):
            payloads = block_payloads(block)
            trailer = create_trailer(block, FLOW_ID, authenticated_bytes(payloads))
            bit_string = bytes_to_bits(trailer)
            for position, data in enumerate(payloads):
                bit = bit_string[position - 1] if mode == "watermark" and position else None
                target = BASELINE_MS
                if bit is not None:
                    target += AMPLITUDE_MS if bit == "1" else -AMPLITUDE_MS
                if previous is not None:
                    deadline = previous + int(target * 1e6)
                    remaining = (deadline - time.monotonic_ns()) / 1e9
                    if remaining > 0:
                        time.sleep(remaining)
                sent = time.monotonic_ns()
                sock.sendto(data, (HOST, forwarder_port))
                rows.append({
                    "packet_number": len(rows) + 1, "block_num": block,
                    "flow_id": FLOW_ID, "position": position, "mode": mode,
                    "intended_bit": bit if bit is not None else "",
                    "original_ipd_ms": BASELINE_MS if previous is not None else "",
                    "target_ipd_ms": target if previous is not None else "",
                    "actual_send_ipd_ms": f"{(sent-previous)/1e6:.6f}" if previous is not None else "",
                    "send_ns": sent, "trailer_hex": trailer.hex() if mode == "watermark" else "",
                    "payload_hex": data.hex(), "payload_bytes": len(data),
                })
                previous = sent
    write_rows(path / "sender.csv", list(rows[0]), rows)


def run_scenario(root, name):
    mode, fault, blocks = SCENARIOS[name]
    path = root / name
    path.mkdir()
    ctx = mp.get_context("spawn")
    rq, fq = ctx.Queue(), ctx.Queue()
    rr, fr = ctx.Event(), ctx.Event()
    receiver_process = ctx.Process(target=receiver, args=(rq, rr, path, mode, blocks))
    processes = [receiver_process]
    try:
        receiver_process.start()
        if not rr.wait(5):
            raise RuntimeError("Receiver failed to start")
        rport = rq.get(timeout=2)
        forwarder_process = ctx.Process(target=forwarder, args=(
            fq, fr, rport, path, fault, blocks * PACKETS_PER_BLOCK))
        processes.append(forwarder_process)
        forwarder_process.start()
        if not fr.wait(5):
            raise RuntimeError("Forwarder failed to start")
        fport = fq.get(timeout=2)
        sender_process = ctx.Process(target=sender, args=(fport, path, mode, blocks))
        processes.append(sender_process)
        sender_process.start()
        for process in reversed(processes):
            process.join(timeout=30)
            if process.exitcode != 0:
                raise RuntimeError(f"{process.name} failed: exit {process.exitcode}")
    finally:
        for process in processes:
            if process.is_alive():
                process.terminate()
                process.join()
    records = json.loads((path / "receiver_blocks.json").read_text())
    states = [record["state"] for record in records]
    print(f"{name}: {', '.join(states)}", flush=True)
    return {"scenario": name, "mode": mode, "fault": fault, "blocks": records,
            "expected": EXPECTED[name], "passed": states == EXPECTED[name]}


def system_information():
    os_release = Path("/etc/os-release")
    container = Path("/proc/meminfo")
    return {"platform": platform.platform(), "python": sys.version.split()[0],
            "os_release": os_release.read_text() if os_release.exists() else "",
            "logical_cpus": os.cpu_count(),
            "mem_total": container.read_text().splitlines()[0] if container.exists() else "",
            "network": "localhost UDP, ephemeral ports, separate sender/forwarder/receiver processes"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True,
                        help="new directory for logs; existing paths are rejected")
    parser.add_argument("--case", choices=list(SCENARIOS) + ["all"], default="all")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    config = {"baseline_ms": BASELINE_MS, "amplitude_ms": AMPLITUDE_MS,
              "tolerance_ms": TOLERANCE_MS, "flow_id": FLOW_ID,
              "packets_per_block": PACKETS_PER_BLOCK, "environment": system_information()}
    (args.output / "config.json").write_text(json.dumps(config, indent=2) + "\n")
    names = list(SCENARIOS) if args.case == "all" else [args.case]
    results = [run_scenario(args.output, name) for name in names]
    (args.output / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    passed = all(r["passed"] for r in results)
    print("LAB RESULTS:", "PASS" if passed else "FAIL", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
