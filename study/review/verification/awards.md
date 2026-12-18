# Independent review of Alberta cost awards

**The revised orders total C$4,922,079.32 in nominal principal across 24 of the 51 initial proceedings.** C$4,837,715.73 covers the initial proceedings after a correction. Four later reviews add C$84,363.59. The median across the 24 files is C$205,255.22. The other 27 files have no amount in this ledger. Treat their costs as unknown.

## Two omitted orders

I checked the 161 Law decision reports and 21 Law orders by title in the 2023–26 portion of the frozen index. I followed proceeding numbers, read the four Law reports indexed with generic decision titles and checked ambiguous links in the original reasons. Two missing awards raised the earlier C$4,849,036.01 total by C$73,043.31.

- The generic title for 28130-D01-2023 concealed a Sollair award. Paragraphs 1–2, note 2 and paragraph 14(1) establish C$48,311.17 for participation on the generation application.
- The title for 30384-D01-2026 referred to the Harvest Sky costs decision by number. Paragraphs 1–4 and 22 award C$12,128.56 jointly to a local group and an association and C$12,603.58 to the town. Decision 30188-D01-2025 paragraph 13 reschedules the same three original obligations. Decision 30188-D02-2025 paragraph 22 dismisses the remaining challenge.

## Reimbursement and payment

- The Frank Lake group included the Alberta Wilderness Association (27486-D01-2023, paragraph 9). The Commission ordered C$278,387.96 payable through counsel to that group (28026-D01-2023, paragraphs 21–22, 37 and 45). Nature Calgary supported a separate participant (27486, paragraph 11). The separate C$17,088.75 award covers that participant alone.
- At Fox Meadows, the Association appears indented under Edgerton Land Advocates in Appendix A (29226-D01-2025, PDF page 44). The C$227,802.78 group award was payable through counsel. Only members with standing qualify (29925-D01-2025, paragraphs 18, 49 and 50). The combined C$506,190.74 is for both groups. Neither order identifies a share for the Association.
- I reconciled interim awards with balances at Aira (28341-D02, paragraphs 25 and 43), Airport City (28366-D02, paragraphs 32, 45–46) and Caroline (29724-D01, paragraphs 2, 28–29). The Aira final order also includes the county’s first award. Caroline’s interim ruling is reported in later reasons. That ruling contributes one entry in addition to the 50 operative clauses in 31 documents.
- Caroline’s review resumed upon confirmation of full payment with interest (29924-D01-2025, paragraph 8). A subsequent order required a C$100 refund plus any related interest (29976-D01-2025, paragraphs 3 and 48). I deducted the principal only. Creekside’s later claim was withdrawn after reported private payment of an undisclosed sum (30380-D01-2025, eFiling 846363, paragraphs 1–3). The orders cannot establish every payment, uncompensated expense or economic loss.

The separate four-row title check gives examples outside the frozen project screen. I found them through costs references, alternative project names and comparison of approval and report titles. The examples demonstrate missed approvals and a refusal. They cannot estimate the number missed. The four examples remain outside the project count and cost ledger.

Run `python -B audit_awards.py --repo path/to/repo --raw path/to/originals` with Python 3.12 and PyMuPDF 1.26.6. The script verifies hashes and issue dates, extracts principal from the final numbered paragraph and reconciles all 51 entries with the ledger and three results tables. It uses the reviewed file links and beneficiary categories. The participant and title checks involved manual judgement.
