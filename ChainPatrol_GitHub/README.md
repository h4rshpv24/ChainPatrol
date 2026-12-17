# ChainPatrol — Virtual Trailer Proof of Concept

I developed this experimental proof of concept to investigate virtual trailers for service function chain security.

## Repository structure

- `baseline/`: Initial source files, logs and baseline results.
- `integrated/`: Integrated prototype, tests and Kali experimental evidence.
- `docs/`: [Technical report](docs/ChainPatrol_Technical_Report.pdf).

## Experimental results

My Kali Linux experiment received 231 of 231 packets. Eight unit tests passed, but only two of five integrated scenarios matched expectations. None of the four honest watermark blocks were recovered successfully. Timing variability limited reliable recovery. This is a research prototype, not a production-ready security system.

## Documentation

See the technical report and integrated documentation for methodology, experimental environment and limitations. AI tools assisted with implementation, documentation and analysis.
