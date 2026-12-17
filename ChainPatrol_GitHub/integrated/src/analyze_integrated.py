"""Recompute the documented integrated metrics from recorded CSV traces."""
import argparse, csv, json, statistics
from pathlib import Path

def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))

def analyze(root):
    summary=json.loads((root/"summary.json").read_text())
    results=[]
    for s in summary:
        case=root/s["scenario"]
        sent=read_csv(case/"sender.csv")
        received=read_csv(case/"receiver.csv")
        by_num={int(r["packet_number"]):r for r in received}
        coded=[r for r in sent if r["intended_bit"]]
        pairs=[(r,by_num.get(int(r["packet_number"]))) for r in coded]
        accepted=[(s,r) for s,r in pairs if r is not None and r["decoded_bit"] != ""]
        errors=sum(s["intended_bit"]!=r["decoded_bit"] for s,r in accepted)
        missing=len(pairs)-len(accepted)
        errors_ms=[abs(float(r["measured_ipd_ms"])-float(s["target_ipd_ms"])) for s,r in pairs if r is not None]
        ipds=[float(r["measured_ipd_ms"]) for r in received if r["position"]!="0"]
        results.append({
            "scenario":s["scenario"],"states":[r["state"] for r in s["blocks"]],
            "expected":s["expected"], "packets_sent":len(sent),"packets_received":len(received),
            "send_payload_bytes":sum(int(r["payload_bytes"]) for r in sent),
            "recv_payload_bytes":sum(int(r["payload_bytes"]) for r in received),
            "encoded_intervals":len(coded),"decoded_intervals":len(accepted),
            "incorrect_decoded_bits":errors,"undecodable_intervals":missing,
            "mean_abs_target_error_ms":statistics.mean(errors_ms) if errors_ms else None,
            "mean_within_block_ipd_ms":statistics.mean(ipds) if ipds else None,
            "max_abs_target_error_ms":max(errors_ms) if errors_ms else None,
            "decoded_bit_error_rate_pct":100*errors/len(accepted) if accepted else None,
            "payload_identical":len(sent)==len(received) and all(a["payload_hex"]==b["payload_hex"] for a,b in zip(sent,received)),
        })
    return results

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("run_dir",type=Path)
    args=parser.parse_args()
    print(json.dumps(analyze(args.run_dir),indent=2))
