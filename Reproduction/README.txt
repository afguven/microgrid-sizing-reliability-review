The cost of supply reliability in renewable microgrids
Critical review and reanalysis, initial evidence in revision 8 | search cutoff 12 December 2026
==============================================================
Extract the entire archive. From the Reproduction directory run

    python reproduce.py > new_analysis.txt

The reference run used Python 3.12.16, NumPy 2.3.5 and Matplotlib 3.10.8.
Use Python 3.11 or later with NumPy and Matplotlib and assertions enabled.
The script is offline. It verifies counts, recreates 35 derived CSV files
and draws six main figures, three for S3 and a flow diagram for S2 in PNG (600 dpi)
and vector PDF. Timestamps can differ between PDF files. The input CSV
hashes are in inputs.sha256. The DOCX, PDF and workbook are static.
Calculations do not reproduce original dispatch, search rankings or
study screening decisions. No independent second reviewer is implied.

Reading order
-------------
Use Supplements S2 and S3 with the article. Appendix A is now in S3. Supplement S1 preserves only the
initial workbook and context inventory. Run ../Verification/verify.py for additional verification checks. The script here runs the original
analyses before the extensions. Earlier counts in analysis.txt are
subsets. Never add them to the combined totals.

integrated_screening.csv   245 positions, 26 queries, 138 distinct records
integrated_values.csv      368 monetary entries from 20 publications
all_annual_changes.csv      59 transitions, 82 costs, six publications
all_comparators.csv         58 settings, 15 initial and 43 later
all_sources.csv             20 economic sources and one relative-only study
references.csv              81 article references with identifiers
bibliography_links.csv      Link and basis for each bibliographic check
query_yield.csv             New records and eligible sources in query order

Search positions have R, U or V identifiers. Read the decision attached to
first_record. Search strings appear in search_queries.csv, update_queries.csv
and extension_queries.csv. Each query requested ten results. In the V
round, four queries returned fewer. V identifiers reserve ten positions
per query. The three screening input files preserve the matching rules.
The files joint_screening.csv and all_values.csv combine only the first
two rounds. All 59 assigned-limit annual cost transitions came from these
rounds. The 24 annual amounts in objectives.csv are separate outcomes.
U02 is retained only as a diagnostic. F identifiers belong to the context
inventory (167 records, 165 mapped). The title audit is separate from the
ranked searches. A bibliographic identity check does not establish a
source claim or eliminate the possibility of an unobserved update.

Common endpoints and additional sources
---------------------------------------
common_choices.csv compares the minima at 0% and 1% in 14 cases.
common_fixed.csv compares 19 method-specific pairs. Both restrict each
case to methods present at both limits. common_omissions.csv reports
the median of study medians for each approach. Positive means a saving.
Figure 5 shows the 14 cases. These comparisons overlap the annual data.

V36 [23] uses the LPSP and RE percentages in the selected designs.
djelfa.csv includes size and contribution columns, copied without unit
conversion. Tables 6–9 use the source's multi-objective salp swarm,
dragonfly, grasshopper and ant lion algorithm labels. djelfa_limits.csv
retains all price ties at a given ceiling and renewable floor. An empty
choice has no price. generation_check.csv recalculates Eq. (24) from
the printed PV, wind and diesel columns and compares intervals under
rounding. generation_sensitivity.csv gives two ceilings with three
denominators or indicators. bounds_screen.csv applies Eq. (25) as well.
The generation columns must be on a common basis for that diagnostic.

V40 [24] and V63 [25] form seven separate groups in objectives.csv.
Each case retains its own loss measure and cost scale. Figure 6 plots
two groups. dominance.csv keeps the main tests and a separate exclusion
of the V63 cost reference. The last two flags identify classifications
that survive half a unit of rounding in each dimension. objective_limits.csv
reports eligibility. A blank third ceiling indicates no extra criterion.
carbon_switches.csv solves the pairwise inequalities for the six V63
alternatives under each critical-load ceiling. Prices use USD per reported
ton and the upper blank is unbounded. No local marginal price is inferred.

V106 [26] records six off-grid irrigation designs. pumping.csv gives the two
monetary measures and pumping_savings.csv computes positive relative savings.
V13 [27] is outside 2022–2026. external_2021.csv retains the 95% renewable
minimum only. fuel_changes.csv compares its annual costs and diesel volumes
with U25. Count adjacent steps separately from overlapping endpoints.
All comparisons use the same technology class within a study. The two
studies need not share a demand trace or a renewable constraint.
V66 [28] supplies review context only.

Earlier inputs
-------------
limits.csv (139) and update_values.csv (113) are the input rows. The scale
of cap_percent is percentage points, so 0.5 means 0.5%. For U47, U62 and
U68 this field records an OUTCOME rather than a limit. In all_values.csv
the same field is named loss_level_percent. R49 is a trade-off scenario
at target settings, with achieved levels recorded separately in diesel.csv.
U02 is for source diagnosis only. The published total cost in U02 is in
millions of USD. The U33 prices are explicit reported amounts. A missing
intermediate level is not interpolated. The U16 and U33 baseline overlap
is discussed in Section 4.6. Each U47 sequence is confined to one run.

Annual costs are never combined with lifecycle or unit prices.
All 82 annual prices at assigned limits are grouped by record, system and method. A step
subtracts the price at the stricter setting from the next price and the
percentage divides by the stricter price. No comparison crosses sites.
annual_changes.csv and comparators.csv refer
only to the first 67 annual prices. Use the files with all_ for full results.
endpoints.csv records the two prices per series used for the study medians.
omissions.csv drops whole publications. extrema.csv uses both extrema for
the conservative dispersion check. boundary.csv tests nearby minimum shares
and repeats the check after removing all particle swarm candidates.

generation.csv stores the four tabulated U25 levels for each technology
mix. generation_floor.csv records local and expanded options for each floor.
Fuel is in litres per year. PV and wind shares refer to generation and are
added only within rows. pareto_designs.csv records five designs in U68.
pareto_choice.csv screens those alternatives. A blank qualifying price
means that no candidate passed the indicated screen. This is never a zero.
pareto_changes.csv holds U47 within-run steps and is outside the annual
analysis. Figure 4 plots the model outputs reported in U25.
Figure S1 is the selection flow in Supplement S2.

Initial inputs and ancillary analyses
-------------------------------------
R26, Ghana, article [1]. Figure 1 and Table 5 in the review use costs.csv.
discrete.csv also gives continuous and discrete annual costs read from Tables
21 and 22 in the publisher PDF, pages 37 and 38. The two final storage counts
are reversed between Table 22 and the narrative on page 39 for CDO and INFO.
The annual costs agree. No hardware attribution is made from the disputed
counts. The code cross-checks all nine discrete costs across three files.

R32, article [10]. energy.csv records 30 rows from source Table 4. The six
cases have five limits each. Figure 2 normalizes costs and annual emissions
to each case's own zero-loss design. delivery.csv uses achieved unmet energy
from Eq. (15). With common demand, an achieved fraction q and a cost ratio r,
the saving per delivered unit is 100 times (1 - r/(1-q)). The dimensionless
break-even multiple is (1-r)/q for positive q. It assumes a linear additional
shortfall cost and no double counting. The paper's renewable fraction follows
its Eq. (16). Its annual emissions measure follows Eq. (17).

alternatives.csv combines 24 rows from source Table 3 and 12 stricter options
from Table 4. Six shared designs at the 2% setting are counted only once in
each case and checked against four reported variables. floor_results.csv
uses separate choices at each renewable floor. It also reports a baseline
with no floor. An empty local candidate set has no price. The expanded set
can remain feasible. A method followed by @1 denotes a design originally
reported at a 1% loss limit. Figure 3 uses the 85%, 90% and 95% floors. The
script verifies that the cheapest qualifying costs in these scenarios are
unchanged when all particle swarm candidates are omitted.

run_checks.csv uses the source Table 2 summaries, with costs from Table 3
retained for comparison. dispersion_bounds.csv uses a necessary population
standard deviation bound with a one-dollar allowance on the maximum minus
mean and a half-dollar allowance on SD. Six rows need reconciliation if
they describe the same 40 observations. No raw values are inferred. Passing
the bound cannot establish that the reported statistics are correct.

R09, article [9]. achieved.csv contains the reported losses and costs from
Tables 3–5. loss_results.csv screens within configurations under alternative
ceilings. replications.csv keeps the separate 25-run summaries in Table 7.
run_contrasts.csv uses Coati minus Hippopotamus. Reported standard errors
are sensitivity calculations at hypothetical correlations of +1, 0 and -1.

R15 and R49, articles [11] and [12]. hydro.csv records Table 3 of Yadav et al.
diesel.csv preserves the first economic scenario in Table 4 of Gharib and
Mohammadbeigi. R18, R03 and R19 retain distinct monetary outcomes in
limits.csv. No levelized cost is converted to an annual total.

Contextual material
-------------------
records.csv contains the 167 F identifiers and supplied coding decisions.
F110 and F111 are held outside the map. Figures A.1–A.3 and Tables A.1–A.2
use the map and stated sensitivity checks. title_signals.csv stores the
overlapping phrase matches. The original full search exports are missing.
cases.csv distinguishes eight article-text cases and seven publisher
summaries in Supplement S4, Tables S4.8–S4.9. None of the seven feeds the matched cost series.
comparisons.csv contains the financing and network contrasts for Table S4.10.
Table 14 gives proposed validation checks. For Table 15, run the script
paired_choice.py under Verification using the sibling Reproduction folder.



Derived CSV files
-----------------
title_signals.csv
annual_changes.csv
comparators.csv
run_contrasts.csv
floor_results.csv
loss_results.csv
dispersion_bounds.csv
delivery.csv
title_audit.csv
all_values.csv
all_annual_changes.csv
omissions.csv
all_comparators.csv
endpoints.csv
generation_floor.csv
pareto_choice.csv
pareto_changes.csv
extrema.csv
boundary.csv
joint_screening.csv
integrated_screening.csv
query_yield.csv
integrated_values.csv
common_fixed.csv
common_choices.csv
common_omissions.csv
dominance.csv
objective_limits.csv
djelfa_limits.csv
pumping_savings.csv
fuel_changes.csv
carbon_switches.csv
generation_check.csv
generation_sensitivity.csv
bounds_screen.csv
