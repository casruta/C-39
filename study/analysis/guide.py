"""Make the project navigator from the same edition as the case files."""
import re
from common import ROOT, RESULTS, read_csv, index, require

def make():
    folder = ROOT/"research/cases"
    cases = read_csv(RESULTS/"cases/cases.csv")
    counts = index(read_csv(RESULTS/"cases/presence.csv"), "project_id")
    order = {"industry":"SAG NPU KIN OST", "electricity":"STC MMT", "legal":"NG TMX CLY CHP",
             "energy":"CGL KXL EAS PNW FRO", "mines":"GRM MR2 AJX KIG MOR", "comparisons":"EWC MGP GEN ACE SUN"}
    anchors={"HYO":""}
    for chapter, ids in order.items():
        titles = re.findall(r"^## (.+)$",(folder/(chapter+".md")).read_text(),re.M)
        for pid, title in zip(ids.split(), titles):
            anchors[pid]="#" + re.sub(r"[^\w -]","",title.lower()).replace(" ","-")
    anchors["TRV"]=anchors["ACE"]
    require(anchors.keys()==counts.keys(), "Check the case navigator")
    body = ["# What happened in the 27 project files?", "",
        "Start with a project below. Each chapter links the evidence for its conclusions, including competing explanations. The [case table](../../results/cases/cases.csv) gives the sponsor, location, investment test and last recorded milestone. Dates mark the latest event in this collection. They need not be the latest development in the world.", "",
        "The original 17 were selected for attention. The second group contains a legal companion, four registry draws, a reserve and three additional development or ownership comparisons plus one further electricity check. The [draw record](../../results/registry/pilot-draw.csv) documents the selection. None is a random sample of the country.", "",
        "For economic analyses, see [two pipeline systems](pipelines.md), [Northern Gateway](gateway.md), [Ajax and Grassy Mountain](mineral-forecasts.md) and [Mary River](mary-river.md). The separate [Alberta review](../alberta-decisions.md) uses initial decisions as its unit.", ""]
    for group, title in ((True,"Original leads"),(False,"Additional files")):
        body += ["## "+title, "", "| Project | Jurisdiction | Version studied | Latest event | Actions | Milestones | Measures |",
                  "| --- | --- | --- | --- | ---: | ---: | ---: |"]
        for row in cases:
            if (row["selection"]=="lead") != group:
                continue
            p=row["project_id"]
            cat=counts[p]
            link=f'[{row["short_name"]}]({row["chapter"]}.md{anchors[p]})'
            body.append(f'| {link} · {p} | {row["province"].replace("|"," · ")} | {row["case_status"]} | {row["last_event"]} | {cat["actions"]} | {cat["events"]} | {cat["measures"]} |')
        body += ["", "### Findings by file", ""]
        for row in cases:
            if (row["selection"]=="lead")==group:
                body.append(f'**{row["short_name"]}.** {row["summary"]}')
                body.append("")
    body += ["## Reading the records", "",
        "A public refusal, a court order and a sponsor’s decision can occur in the same family. The status identifies the version examined. Reopening a review, allowing exploration or starting work on a replacement does not establish construction of the earlier proposal. Counts include contextual records before November 2015 and do not measure importance.", "",
        "Use the project code to join [events](../../results/cases/events.csv), [interventions](../../results/cases/actions.csv), [estimates](../../results/cases/measures.csv) and [search limitations](../../results/cases/searches.csv). Where an action has a [second reading](../../results/review/actions.csv), use its reviewed grade. Follow the source codes to the [evidence register](../evidence/README.md).", ""]
    (folder/"README.md").write_text("\n".join(body).replace("a reserve and three additional development or ownership comparisons plus one further electricity check","a reserve and four additional development or ownership comparisons").replace("### Findings by file","### What the original files show",1).replace("### Findings by file","### What the comparisons show"),encoding="utf8")

if __name__ == "__main__":
    make()
