# ChainPatrol integrated Kali test

This isolated teaching lab sends fixed synthetic UDP packets over localhost only.
It starts separate sender, forwarding, and receiver processes. It does not
replace the original ChainPatrol source or logs.

From the extracted directory (the one containing src/ and tests/):

    python3 -m unittest discover -s tests -v
    python3 src/integrated_lab.py --output kali_run
    python3 src/analyze_integrated.py kali_run > kali_metrics.json

The output directory must not exist before running; choose a different name
for a repeated experiment. The five scenarios take approximately 23 seconds.
A run may fail a scenario if actual timing drifts outside the accepted bands.
Keep the resulting logs even if a test fails.

The reference results were generated on a separate Debian Linux environment,
not on the candidate's Kali VM. The new Kali run will produce independent
evidence. All sources use Python's standard library. The code is AI-assisted
and should be reviewed by the candidate before assessment submission.
