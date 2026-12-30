Follow-up evidence and analytical checks | 15 December 2026
Publication window 1 January 2022 through 12 December 2026

The parent README gives the run sequence. Retain the sibling Reproduction
and Verification folders. Run analyse.py before audit.py and figure7.py.
Run with assertions enabled. No external data, web service or AI is needed
to recalculate the numerical results. Text retrieval and assessment preceded
this dataset. The scripts do not recreate or certify those decisions.

Search and screening
extension_queries.csv records the literal query, the retrieval date and
complete URL for A to D. A–C were bulk queries. D was a capped relevance
query. Results can change if repeated. retrieval.csv contains returned
positions and the first linked identifier. triage.csv is keyed by that
first identifier. Use first == ID in retrieval.csv for the primary rows.
A secondary record supplied an abstract only when the first lacked one.
oa_url means a candidate open access route, not proof of successful access.
Only directly accessible PDF routes were attempted in the batch. Some DOI
links were converted to publisher PDF routes. Redirects and errors vary.
A PDF status records extraction of searchable text, not independent review
of every page. prior_followup.csv covers the 82 original unconfirmed
entries. See S4 for overlaps. Failed requests describe a particular route
and do not exclude separate targeted web inspections. Empty identifiers
are unknown. The prior classifications are preserved in Reproduction.
A053 was linked to V47 by identical PDF checksum and source URL. The
remaining matches used DOI or normalized title as described in S4.

The three regular expressions in patterns.txt are in order of annual cost,
reliability and sweep. A hit is 1, otherwise 0. Before searching, use
' '.join(text.lower().replace('-',' ').split()). Use title and available
abstract together for metadata. Text in a reference list can trigger
a hit. These are routing signals only. The per-record assessment field is
a decision log, not a claim to have established ineligibility from a title.
audit.py checks the flag logic and identifiers from retained fields.
Publisher PDFs, proprietary abstracts and third-party source text are
not redistributed. Use the links and recorded hashes for version checks.

Annual comparisons
ethiopia.csv gives Table 6 of [82] in row order. The second transcription
in table6_pdf_check.csv checks numerical columns against the PDF. In the
first file, the source presents targets of 0, 1, 3 and 5 percent in each
system, with ZOA then GWO for each target. Annual costs are USD/year.
annual_ledger.csv merges this recovery with the initial 82 observations.
The within, above and unknown labels compare reported losses with targets.
Unknown refers to missing usable values here, not necessarily to omissions
in the source. Both endpoints must qualify for a step to pass. Percentages
are on a 0 to 100 scale unless the column explicitly says fraction.
expanded_steps.csv uses a positive sign for a saving. The earlier
all_annual_changes.csv uses a negative sign for a decrease.
influence.csv includes one-paper and leave-one-paper-out summaries.
interval_cases.csv uses the lowest reported cost at each endpoint among
methods available at both. The minimum is taken again in each screen.

Boundary analyses
present_cost.csv gives [83] on its own net present cost basis. GA, ACO,
FA and PSO mean genetic algorithm, ant colony optimization, firefly
algorithm and particle swarm optimization. boundary_cases.csv separates
[84] and [85] from annual metaheuristic sizing. Values use the printed
fractional settings. For [84] prefer USD 172221.7 in Table 7 to 172221.5
in the discussion. No exchange or annualization factors were imposed.

Renewable shares
share_segments.csv contains the unrounded interval endpoints as printed.
For a row, above_pct < floor <= through_pct, also admitting 0 in the first
interval. Cases are distinct within study. Empty price fields mark undefined
values. share_counts.csv combines outcome counts across all nine cases.
price_margins.csv tests the two initially winning designs at 90 percent.
Negative differences indicate a loss of guaranteed superiority of the
original winner. The expanded choice set still contains the local winner.

Reference identifiers
bibliography.csv contains the current 85 entries in citation order.
added_references.csv links [82–85] to source tables and retrieval IDs.
Reproduction/references.csv is the archived initial bibliography. Keep its
original entries for the initial analysis. Use the current bibliography
for formatted citations, including the author order corrected for [56].
