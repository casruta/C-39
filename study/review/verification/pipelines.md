# Independent economics review

I checked the collector’s 17 December 2026 files against the saved public originals, including rendered financial statements, tariff schedules and the Parliamentary Budget Officer’s sensitivity table. The 108 recorded measures and 41 computed results reconcile. I found no material arithmetic error. The evidence supports comparisons of observed pipeline service, system finances and selected public cash flows. It cannot identify incremental Canadian value added attributable to organized action.

## Trans Mountain

- The 300,000 barrels per day rating assumes 20% heavy and 80% light product (E003, PDF 2). Describe this as the pre-expansion rating. The report does not establish the original engineering design. At 890,000 after expansion the nominal change is 590,000 (E001).
- I summed the reported products at each delivery point and weighted each month by calendar days using E100, E103 and E104. Annual deliveries grew by 413,355 barrels per day between 2023 and 2025. The adjacent 12-month windows give 352,083. The archived 2023 comparison gives 415,237. May 2024 is 411,119 in the current regulator file and 412,000 in E134 (PDF 6). That gap exceeds nearest-thousand rounding. The annual means agree with issuer rounding. April’s maintenance estimate produces a 140% ratio, so avoid treating monthly availability as a hard ceiling.
- E002 (PDF 12, 14 and 19) and E017 (PDF 8) support $2,584 million fixed Canadian revenue plus a $36 million adjustment. Allocating zero to all of the $318 million mixed fee category to Canada gives $2,620–2,938 million if both shares are non-negative. This covers the whole Canadian system. The separate regulatory revenue series (E159) increases by $2,438.9 million using the GDP deflator or $2,442.8 million using CPI in 2025 dollars. Keep that comparison separate from consolidated accounts and domestic value added.
- E024 (PDF 2) prints $88.4308 per cubic metre against components totalling $88.4307. Retain the published rate and residual. Tariffs vary by route and contract, with additional charges.
- The 295 days to certificate and 357 days to reported restart overlap (E031, E034, E035). Neither measures the service delay. I read the six matched reference-cost and utilization columns in E045 (PDF 16). The one-year shifts reduce system financial NPV by $1,100, $1,000 and $1,000 million for contracts and $700 million at each cost-of-service rate. E048 (PDF 8) prints a separate $1,200 million decline against a $1,100 million difference between displayed levels. The reason remains unresolved. E050 (PDF 5) excludes earlier sunk costs.

## Keystone XL

The old US$866.875 million toll illustration (E138, PDF 34, 35 and 48) uses 380,000 barrels daily for 365 days. Applying that toll to the 2020 proposal would mix vintages. Its 690,000 contracted barrels daily included 115,000 shifted from existing agreements (E061). The US permit revocation preceded the commercial termination (E065, PDF 5 and E066).

In thousands of Canadian dollars, investing cash flows were −1,036,124 + 631,781 − 1,035,002 + 119,329 = **−1,320,016** (E067, PDF 29, E072, PDF 114, E074, PDF 32 and E075, PDF 38). The repurchase preceded revocation. The 16 June 2021 guarantee payment discharged the obligation already provided for. Exclude the allowance, financing and residual carrying value. E158 reports an award on 30 October 2026 without establishing proceeds in the accounts through March.

## Verification limits

Run `python -B audit_economics.py --tables path/to/economics --raw path/to/originals` with Python 3.12 and Poppler 25.03.0. I checked 1,745 cells across 16 files and all 166 supplied hashes covering 60 distinct originals. The script uses the supplied labels to match independently read observations. It checks some fields against manual transcriptions. I did not refetch the sources or obtain confidential model inputs. Social discounting and causal attribution remain unsupported.
