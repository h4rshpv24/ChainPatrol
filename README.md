# ChainPatrol - Virtual Trailer Proof of Concept

My project investigates virtual trailers for service function chain security with a three-process localhost UDP testbed.

- [Technical report (PDF)](ChainPatrol_GitHub/docs/ChainPatrol_Technical_Report.pdf)
- [Project overview and baseline run instructions](ChainPatrol_GitHub/README.md)
- [Integrated prototype and run instructions](ChainPatrol_GitHub/integrated/README.md)
- [Recorded Kali experimental metrics](ChainPatrol_GitHub/integrated/kali_metrics.json)

- [Independent Debian verification (raw traces and metrics)](ChainPatrol_GitHub/integrated/debian_verification/)

My eight unit tests passed. My Kali experiment did not recover the honest virtual trailers, while a separate AI-assisted Debian verification of my unchanged source passed all five scenarios and recovered all four honest blocks. The report distinguishes the two environments and documents the limitations. This is a simplified research prototype.

I used AI assistance for implementation, documentation and experimental analysis.
