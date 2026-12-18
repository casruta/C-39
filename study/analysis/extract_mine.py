"""Pin short excerpts and arithmetic inputs for Mary River. Supply B199.pdf, B481.pdf and FXA.json."""
from pathlib import Path
import re
import sys
import unicodedata
import pymupdf
from common import D, digest, INPUTS, index, load_json, norm, read_csv, RECORDS, require, save


def extract(raw):
    target = RECORDS / "H"
    money = INPUTS / "mine"
    b = index(read_csv(RECORDS / "B" / "sources.csv"), "source_id")
    docs, refs = {}, []
    for key in ("B199", "B481"):
        p = raw / (key + ".pdf")
        require(digest(p) == b[key]["sha256"], key)
        docs[key] = pymupdf.open(p)

    def page(n):
        key = "B199" if n < 512 else "B481"
        return norm(unicodedata.normalize("NFKC", docs[key][n - 1].get_text()))

    def cite(i, n, label, text):
        entry = b["B199" if n < 512 else "B481"].copy()
        require(text in page(n) and 0 < len(text.split()) <= 24, (i, n, text))
        if n >= 512:
            entry["title"] = "Application record, CL-26-00000219-0000, Nunavut Iron Ore consolidated financial statements for 2025"
        entry.update(source_id=f"H{i:03}", locator=f"PDF p. {n}, {label}", excerpt=text)
        refs.append(entry)

    cite(1, 179, "EcoTec disclaimer", "this report is based on the best available data from Baffinland, Hatch, Knight Piésold")
    cite(2, 179, "EcoTec model", "based on the Statistics Canada Input-Output Model")
    cite(3, 199, "I-6, federal mineral royalties, IIBA, land lease, funding, aggregate and total",
         "Total $1,421.7 $396.0 $73.1 $65.6 $27.6 $1,984.1")
    cite(4, 200, "Inuit payments", "1.19% of Net Sales Revenue")
    cite(5, 200, "Inuit payments, text", "Aggregate Royalties could bring in $82.3 M")
    cite(6, 204, "II-1, iron ore", "Value of exports (iron ore) $27,123.2")
    cite(7, 204, "II-1, import leakage", "Total imports $9,366.9 Exports Net of Imports $17,756.3")
    cite(8, 207, "II-2, Nunavut", "Total $537.3 $1,027.1 $17,756.3 $19,320.7")
    cite(9, 208, "Canada, text", "From a total GDP estimated at $242,6 M in 2017")
    cite(10, 209, "II-3, Canada", "2017 $49.9 $0.0 $196.3 $246.2")
    cite(11, 209, "II-3, Canada", "2025 $296.7 $501.4 $255.9 $1,053.9")
    cite(12, 209, "II-3, Canada, consumer, investment, net exports, total", "Total $6,836.5 $6,074.4 $17,756.3 $30,667.2")
    cite(13, 209, "II-3, note 7", "includes neither profit nor depreciation values associated with the Mary River Project")
    cite(14, 211, "II-4, Nunavut and Canada", "Total 16,221 136,745")
    cite(15, 214, "II-5, Nunavut, payroll, fuel, corporate, other and total", "Total $51.3 $182.5 $321.0 $125.0 $679.9")
    cite(16, 215, "Royalty treatment", "Federal Mineral Royalties are assigned to Inuit associations and not the federal government")
    cite(17, 216, "II-6, federal, fuel, aggregate, corporate, other and total", "Total $80.2 $35.8 $359.7 $1,203.4 $1,679.1")
    cite(18, 219, "II-7, totals including non-government receipts", "Total $1,984.1 $679.9 $1,679.1 $4,343.1")
    cite(19, 219, "II-7, selected row", "2025 $22.3 $14.7 2.4 2.5 $65.5 $113.7")
    cite(20, 219, "II-7, selected row", "2037 $252.4 $139.8 27.1 23.8 $197.8 $702.3")
    cite(21, 512, "Auditor opinion", "We have audited the consolidated financial statements of Nunavut Iron Ore Inc.")
    cite(22, 512, "Going concern", "a material uncertainty exists that may cast significant doubt")
    cite(23, 516, "Statement of loss in USD millions, 2025 and 2024", "Revenue from sale of ore 595.6 $ 568.5 $ Hedge (loss) gain (8.5) 45.5 Net revenue Note 20 587.1 614.0")
    cite(24, 516, "Cost of sales", "Production costs Note 21 410.2 445.9 Depreciation, depletion and amortization Note 9 179.5 149.9 Total cost of goods sold 589.7 595.8")
    cite(25, 516, "Gross result", "Gross (loss) profit (2.6) 18.2")
    cite(26, 516, "Tax and net loss", "Income tax (recovery) expense Note 17 (85.1) 21.5 Net loss and net comprehensive loss (545.1) $ (153.3)")
    cite(27, 519, "Note 1, perimeter", "NIO is the sole shareholder and limited partner of BIM Corp and BIM LP, respectively.")
    cite(28, 549, "Note 11, allocation", "Goodwill is allocated to a single CGU, being the Mary River mining operation.")
    cite(29, 549, "Note 11, drivers", "an increase in the discount rate from 8.0% to 9.0%")
    cite(30, 549, "Note 11, drivers", "changes in the timing of future production and capital development, including assumptions related to the Steensby component")
    cite(31, 550, "Note 11, benchmark", "The long-term 62% iron ore price assumption is approximately $114 per tonne")
    cite(32, 550, "Note 11, real rate", "A real post-tax discount rate of 9.0%")
    cite(33, 550, "Note 11, goodwill", "the recoverable amount of the CGU was $423.0 million below its carrying value")
    cite(34, 550, "Note 11, separate rate shock", "a 1% increase in the discount rate would decrease the recoverable amount by approximately $1,270.0 million")
    cite(35, 551, "Note 11, separate price shock", "a $10 per tonne decrease in long-term iron ore prices would decrease the recoverable amount by approximately $147.0 million")
    cite(36, 559, "Note 17, timing", "Deferred tax (recovery) expense")
    cite(37, 563, "Note 20, cargo", "Sales - Europe 608.1 $ 612.0")
    cite(38, 563, "Note 20, reconciliation", "True-up1 7.8 (16.7) Port dues 5.7 4.3 Stocking charges and sales commissions (26.0) (31.1)")
    cite(39, 563, "Note 20, stockpiles", "except for ore sold from European Stockpiles")
    cite(40, 563, "Note 20, final price", "the final price is determined during a future quotational period")
    cite(41, 564, "Note 21, production costs", "Royalties 2.8 3.8 Milne Fixed Royalty 5.5 2.2 Inventory impairment (reversal) (0.1) 14.7")
    cite(42, 564, "Note 23, financing", "two separate royalty agreements with shareholders")
    cite(43, 516, "Consolidated units", "EXPRESSED IN MILLIONS OF UNITED STATES DOLLARS UNLESS OTHERWISE STATED")
    cite(44, 516, "Goodwill", "Impairment of goodwill Note 11 423.0")
    cite(45, 564, "Timing of restructuring", "During 2024, the Company undertook a workforce reduction following the decision to suspend its Sustaining Operations Proposal")
    cite(46, 211, "II-4, Nunavut and Canada in 2025", "2025 820 3.2 5,903")
    cite(47, 214, "II-5, territorial fiscal revenues, 2025", "2025 $2.3 $7.3 $0.0 $5.0 $14.7")
    cite(48, 216, "II-6, federal fiscal revenues, 2025", "2025 $3.2 $11.9 $0.0 $50.4 $65.5")
    cite(49, 199, "I-6, 2025", "2025 $0.0 $13.5 $2.4 $3.7 $2.8 $22.3")
    cite(50, 200, "Royalty timing", "FMR payments would flow over the 2030-2037 period")
    cite(51, 200, "Inuit land lease, text", "Payments for use of Inuit-owned land (IOL Land Lease) could reach a total of $65.6 M")
    # Rendered multi-line headers are in a different order than plain extraction.
    tokens = docs["B199"][198].get_text("words")
    for low, high, head, footer in [(219,282,"Lease","$73.1"), (282,387,"Funding","$65.6"),
                                    (387,446,"Aggregate","$27.6")]:
        col = [(y,t) for x,y,_,_,t,*_ in tokens if low <= x < high]
        require(any(160<y<207 and t==head for y,t in col), head)
        require(any(600<y<610 and t==footer for y,t in col), footer)
    save(target / "sources.csv", refs)
    reg = r"(20\d\d(?:-49)?) \$([\d,.]+) \$([\d,.]+) [\d.]+ [\d.]+ \$([\d,.]+) \$([\d,.]+)"
    rows = []
    for year, *nums in re.findall(reg, page(219)):
        inuit, nu, fed, total = (D(t.replace(",", "")) for t in nums)
        # Cross-check three separate tables before calculating differences.
        for n, value in ((199, inuit), (214, nu), (216, fed)):
            if n == 199 and year == "2041-49":
                require(value == 0, "after mine closure")
                continue
            values = re.search(year + r" ((?:\$[\d,.]+ )+)", page(n))
            require(values and D(values[1].split()[-1][1:].replace(",", "")) == value,
                    f"cross-table mismatch for {year} on page {n}")
        rows.append(dict(period=year, three_recipients_cad_m=inuit + nu + fed,
                         displayed_combined_cad_m=total, source="H018"))
    require([r["period"] for r in rows] == [str(i) for i in range(2017, 2041)] + ["2041-49"], rows)
    save(money / "reconciliation.csv", rows)
    fx = load_json(raw / "FXA.json")
    require(fx["seriesDetail"]["FXAUSDCAD"]["metadata"]["unit"] == "Canadian dollars per US dollar", "FX")
    save(money / "exchange.csv", (dict(year=r["d"][:4], cad_per_usd=r["FXAUSDCAD"]["v"],
                                       series="FXAUSDCAD") for r in fx["observations"]))


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
