# AUC generation decisions, independent second reading

This file measures collective requests, decisions on generation and the links stated in the reasons. It covers Alberta in 2023–25. Refusal does not establish cancellation or an effect caused by a participant.

## Coverage

The frozen December 17, 2026 UTC AUC Decisions index contains 5,000 distinct eFiling IDs. The three complete years contain 3,141 entries and 1,020 decision reports. A case-insensitive whole-word search for wind, solar or photovoltaic in the description matched 309 reports. All IDs and dates matched the supplied screen. Whitespace accounted for 81 title differences.

I checked every title. Five reports joined the original 60 candidates. Bright Meadows (29985), Nova (27589) and Sollair (27582) include initial generation. Peace Butte Wind (29945) and Sunnynook (29101) concern previously approved generation. Another 244 exclusions rest on titles alone.

`screening.csv` traces all 309 titles by ID. `sealed.csv` covers 65 report reviews. Restrict analysis to the 51 rows with `include=yes`. Excluded rows retain scope evidence. English terms, ambiguous titles and index coverage limit discovery. Registry costs and later review rulings are outside this reading.

## Judgments to reconcile

- `organized` requires collective opposition to approval, a siting change, material term or other adverse request. `any_concern` includes individual and withdrawn concerns. No means none identified in the reasons. Unclear preserves unresolved identities and positions.
- Rising Sun uses 29312-D01 for issue and 29312-D02 for reasons. Its group expert recommended monitoring. Visual and property evidence mattered to refusal. Test excluding expert recommendations, Lethbridge’s jointly presented family objection (28866) and CNOOC’s compliance demands at Sollair.
- Environmental membership appears in Fox Meadows Appendix A, printed page 40, and Foothills ¶9. The reports do not isolate that member’s influence. Fox Meadows cites a municipal setback and residential impacts. Foothills also cites provincial evidence of bird risk. Cold Lake First Nations supported the project.
- Airport City ¶190 links conditions to the Métis association. Compare ¶118 on limits to reclamation participation. Willow Ridge’s assessment request before consent or support leaves the remedy sought from the AUC unclear. Buffalo Trail records Indigenous rights and denied standing without an adverse demand. Winnifred ¶6 gives neither identity nor position.
- `direct_link` includes express use of organized input in refusal reasoning. Read `link_type` before assigning credit. A panel can weigh evidence without changing its vote. A negative row can preserve contrary evidence or an applicant commitment.
- Sweetgrass expressly excludes infrastructure from part of the site. Willow Ridge requires mapping without identifying a definite exclusion. Airport City requires a revised layout. Test the boundary between partial and conditional approvals. Separate connection denials leave generation approvals intact. Proteus 29592 follows 28325.

## Verification

Only 14 initial rulings disclose an exact filing, submission or registration day. `elapsed_days` runs to issue. It cannot measure delay caused by a party. Check Buffalo Trail footnote 17 separately. Valhalla registered a proceeding before applying. Aira gives only a month. Pause flags use explicit statements or established overlap from August 3, 2023 through February 29, 2024. Revisions include documented design, assessment, record or commitment changes before decision. Restrict `revision_basis` to design for a narrower check.

Python 3.12.14 reconciled keys and dates. Poppler 25.03.0 layout text and PyMuPDF 1.26.6 word coordinates agreed on all 351 excerpts and physical pages. `evidence.csv` retains line rectangles in points from top left. Unnumbered covers have blank printed pages. Visual checks confirmed the Fox Meadows roster, Buffalo Trail date, Winnifred’s missing ¶4 and Nova’s redacted page 12. Willow Ridge’s August corrigenda corrected capacities. May 5 remains the issue date.

`manifest.csv` gives official URLs, retrieval times and hashes. Verify with `sha256sum --check SHA256SUMS`. Rebuild into a separate empty directory using `python -B export.py PATH` with sibling inputs intact. Keep adjudication separate.
