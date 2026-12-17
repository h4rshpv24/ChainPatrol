# Independent Debian verification

This directory records a new trial executed by an AI assistant during verification of my existing ChainPatrol submission on December 16, 2026. It was executed in a separate Debian 13 environment (Python 3.12.16), not by me on my Kali VM. The previously submitted Python source was unchanged. My Kali results remain in `../kali_run/` and are not replaced by this trial.

## Result

All five scenarios matched their expected states, all 231 datagrams were received, and all four honest watermarked blocks were recovered. The modified payload produced ATTACKED; a timing disturbance produced UNDECODABLE. In the two honest watermark trials, all 128 intended timing bits decoded correctly. This is evidence of a successful run on this environment, not proof of reliability under other conditions.

## Evidence

- `run/config.json`: recorded environment and timing parameters.
- `run/summary.json`: expected and observed states and decoded fields.
- `run/<scenario>/sender.csv`, `forwarder.csv`, `receiver.csv`, `receiver_blocks.json`: original run outputs.
- `debian_metrics.json`: metrics computed by the unchanged analyzer.
- `console.txt`: transcript of the observed integrated process output and exit status.
- `source_manifest.json`: SHA-256 hashes of the unchanged integrated source and test files, and the verified pre-update repository commit.

To reproduce with a fresh directory, in the integrated source directory run:

```bash
python3 -m unittest discover -s tests -v
run_id="verification_$(date +%Y%m%d_%H%M%S)"
python3 src/integrated_lab.py --output "$run_id"
python3 src/analyze_integrated.py "$run_id" > "${run_id}_metrics.json"
```

See the technical report for a comparison of the two environments and the prototype limitations.
