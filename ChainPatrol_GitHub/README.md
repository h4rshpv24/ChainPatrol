# ChainPatrol - Virtual Trailer Proof of Concept

My experimental proof of concept investigates virtual trailers for service function chain security.

## Repository structure

- [Baseline source and evidence](baseline/): initial Python scripts, logs and baseline results.
- [Integrated prototype and run instructions](integrated/README.md): complete localhost testbed, unit tests and Kali experimental evidence.
- [Technical report](docs/ChainPatrol_Technical_Report.pdf): methodology, findings and limitations.

## Running the code

Use Linux and Python 3; no third-party Python packages are required.

For the baseline, work from `baseline/` in three terminals, preserving existing logs before starting a new run:

1. Receiver: `python3 -u src/receiver.py`
2. Forwarder: `python3 -u src/forwarder.py`
3. Sender: `python3 src/sender.py`

The sender transmits 100 synthetic UDP packets. Stop the receiver and forwarder with Ctrl+C after the transmission finishes.

For the integrated prototype, follow the [integrated README](integrated/README.md). Its instructions use a fresh output directory so that previous experimental evidence is not overwritten.

## Experimental results

My Kali Linux experiment received 231 of 231 packets, and eight unit tests passed. Two of five integrated scenarios matched expectations, but none of the four honest watermark blocks was recovered. A separate [AI-assisted Debian verification](integrated/debian_verification/) of my unchanged source subsequently matched all five scenarios, received all 231 packets and recovered all four honest blocks. That independent trial was not run by me on my Kali VM. The contrast demonstrates successful recovery under the observed Debian conditions while exposing timing limitations in Kali. This is a research prototype, not a production-ready security system.

I used AI assistance for implementation, documentation and experimental analysis.
