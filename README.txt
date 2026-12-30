Supply reliability and the cost of renewable microgrids
Data and code for a critical review of metaheuristic sizing studies
Aykut Fatih Güven | Yalova University | Release R9 | 15 December 2026

Unzip the archive in a writable directory and retain its structure.
Requirements are Python 3.11 or later, NumPy and Matplotlib. From the
directory containing the three folders, execute in this order.

python Reproduction/reproduce.py
python Verification/verify.py
python Verification/paired_choice.py
python Extension/analyse.py
python Extension/audit.py
python Extension/figure7.py

The first command rebuilds the initial selection summaries and figures.
The next two check the initial prices, service and renewable requirements.
The last three compute the expanded results, check the record counts and
draw Figure 7. The Figures directory is generated automatically. Regenerated
PDF metadata can differ. The data tables use comma-separated UTF-8 files.
Use the README in each directory for evidence scopes and variable names.
manifest.sha256 records hashes of the distributed files before any rerun.

Reproduction and Verification preserve the original analyses in S1–S3.
Extension, described in S4, adds a targeted search, a recovered study,
alternative endpoints and a full sweep of renewable share limits.
Initial and expanded counts are nested and must not be summed.
Seven articles provide 106 annual observations in 29 series. The nine
dual-constraint cases in two studies are a separate comparison.
No hourly dispatch records or independent human screening are implied.
The analytic files do not contain third-party full texts or abstracts.
Original research articles are identified in Extension/bibliography.csv.

The final screening addendum is Extension/access_followup.csv. Three method exclusions leave 78 unresolved original records. The annual data are unchanged.
