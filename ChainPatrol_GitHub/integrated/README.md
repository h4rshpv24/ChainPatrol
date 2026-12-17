# ChainPatrol integrated prototype

My integrated prototype uses three separate Python processes (sender, forwarder and receiver) to exchange fixed synthetic UDP datagrams over localhost. It uses only Python's standard library and does not change the baseline source or logs.

## Run the prototype

Use a Linux terminal in the integrated source directory (the directory containing `src/` and `tests/`). Run the tests, then run and analyze a new experiment:

```bash
python3 -m unittest discover -s tests -v
run_id="kali_run_$(date +%Y%m%d_%H%M%S)"
python3 src/integrated_lab.py --output "$run_id"
python3 src/analyze_integrated.py "$run_id" > "${run_id}_metrics.json"
```

The output directory must not already exist. Use a fresh name for every rerun to preserve historical data. The five scenarios take approximately 23 seconds under nominal timing; actual runtime may vary. A completed run returns exit status 1 if any scenario differs from its expected classification. The resulting traces remain useful for analysis, including unsuccessful runs.

## Experimental configuration

- Baseline IPD: 100 ms; watermark amplitude: 20 ms.
- Bit 0 targets 80 ms; bit 1 targets 120 ms.
- Decode tolerance: ±12 ms around each target; intervals outside both accepted bands are undecodable.
- Each block contains 33 datagrams: one anchor and 32 encoded intervals.
- Virtual trailer: 8-bit BlockNum, 8-bit FlowID and 16-bit truncated HMAC-SHA256. FlowID is 5 and the expected block number starts at 1.
- The receiver and forwarder bind dynamically allocated localhost UDP ports.

## Recorded evidence and limitations

My Kali run received 231 of 231 datagrams; eight unit tests passed. Two of five scenarios matched expectations, but none of the four honest watermark blocks was successfully verified. The timing instability and unsuccessful recovery are documented in the technical report. The historical traces are preserved separately from new runs. An independent [Debian verification](debian_verification/) was executed by an AI assistant using the unchanged source and configuration in Debian 13. All five scenarios passed, 231/231 datagrams arrived, and all four honest watermark blocks were recovered. This is separately archived evidence, not a result I obtained on my Kali VM. The source archive and repository run instructions apply to both environments.

I used AI assistance for code development, documentation and experimental analysis. This is a simplified research prototype, not a production-ready security system.
