// One addressable view per table, row or original source reference.
const el = id => document.getElementById(id);
const { tables, records, projects, reviewed } = JSON.parse(el("research-payload").textContent);
const fr = document.documentElement.lang === "fr";
const t = (english, french) => fr ? french : english;
const root = "/posts/canadian-development-projects/";
const report = "https://github.com/casruta/casruta.github.io/blob/main/reports/projects/";
const tableNames = {
  projects: t("Proposed work", "Travaux proposés"),
  outcomes: t("Project outcomes", "Résultats des projets"),
  organizations: t("All group actions", "Toutes les interventions"),
  opposition: t("Opposition and objections", "Opposition et objections"),
  mechanisms: t("How groups intervened", "Moyens d’intervention"),
  judgments: t("Court rulings", "Décisions judiciaires"),
  approvals: t("Approval history", "Étapes des projets"),
  support: t("Support", "Appuis"),
  legislation: t("Bill C-39", "Projet de loi C-39"),
};
const scopes = {
  projects: t("Planned capacity describes the proposal. It does not measure actual production.",
    "Les capacités prévues décrivent les projets. Elles ne mesurent pas la production réelle."),
  outcomes: t("Each date identifies the event described. Expand a row for the proposal and its sources.",
    "Chaque date correspond à l’événement décrit. Dépliez une ligne pour consulter la proposition et ses sources."),
  organizations: t("One row per action. A group can take different positions over time.",
    "Une ligne par intervention. La position d’un groupe peut évoluer."),
  opposition: t("An objection can concern one condition or route. It need not oppose the entire project.",
    "Une objection peut viser une seule condition ou un tracé sans remettre en cause tout le projet."),
  mechanisms: t("The evidence rating applies to the specific effect shown. A group can win a hearing and have no proven role in the final withdrawal.",
    "La cote concerne l’effet indiqué. Un groupe peut obtenir une audience sans que son rôle dans le retrait final soit établi."),
  judgments: t("Selected rulings include earlier proceedings, U.S. orders and the Line 9 comparison outside the 17 projects. A procedural win can leave the ultimate decision open.",
    "La sélection inclut des décisions antérieures, des ordonnances américaines et le cas comparatif de la canalisation 9, hors des 17 projets. Une victoire sur un point de procédure peut laisser la décision finale en suspens."),
  approvals: t("Selected milestones include earlier proceedings. Dates show the available precision.",
    "Les étapes retenues incluent des procédures antérieures. La précision des dates varie selon les sources."),
  support: t("Includes conditional support and preferences about a single step or route.",
    "Comprend les appuis conditionnels et les préférences pour une étape ou un tracé précis."),
  legislation: t("Based on the House third-reading text. These rules cannot explain decisions made before the law.",
    "D’après le texte adopté en troisième lecture à la Chambre. Ces règles ne peuvent expliquer des décisions antérieures à la loi."),
};
const dataset = el("dataset"), project = el("project"), query = el("query"), sort = el("sort");
const results = el("results"), more = el("more");
const normalize = s => s.normalize("NFD").replace(/\p{M}/gu, "").replace(/[’']/g, "").toLowerCase();
const option = (select, value, label) => select.add(new Option(label, value));
function add(parent, tag, text = "", cls = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  parent.append(node);
  return node;
}
function link(parent, label, href) {
  const a = add(parent, "a", label);
  a.href = href;
  return a;
}
function disclosure(parent, label) {
  const box = add(parent, "details");
  add(box, "summary", label);
  return box;
}
function sourceLinks(parent, row) {
  const line = add(parent, "div", "", "reference-list");
  for (const id of row.sources.split("|")) link(line, id, "../sources/#" + id);
}
function showRow(body, row, active) {
  const tr = add(body, "tr");
  const head = add(tr, "th");
  head.scope = "row";
  const key = dataset.value;
  const title = row.organization || row.group || row.provision || row.project;
  add(head, "strong", title);
  if (title !== row.project) add(head, "div", row.project, "record-meta");
  if (row.date) add(head, "div", row.date, "record-meta");
  if (row.project_id === "CHP") add(head, "div", t("Line 9 · comparison", "Canalisation 9 · comparaison"), "record-meta");
  if (row.date && row.date < "2015-11-04") add(head, "div", t("Earlier context", "Contexte antérieur"), "record-meta");
  const cell = add(tr, "td");
  cell.lang = "en";
  const heading = row.stage || row.position || row.mechanism || row.citation;
  if (heading) add(cell, "strong", heading[0].toUpperCase() + heading.slice(1), "row-title");
  if (row.decision_maker) add(cell, "div", row.decision_maker, "record-meta");
  if (row.judges) add(cell, "div", row.judges);
  if (row.intervention) add(cell, "div", row.intervention);
  add(cell, "div", row.result || row.action || row.effect || row.ruling || row.decision || row.rule || row.proposed_work);
  if (row.limit || row.qualification) add(cell, "div", row.limit || row.qualification, "qualification");
  const evidence = add(tr, "td");
  add(evidence, "div", row.classification, "record-meta");
  const detail = disclosure(evidence, t("View evidence", "Voir les preuves") + " (" + row.sources.split("|").length + ")");
  sourceLinks(detail, row);
  link(detail, "#" + row.id, "#" + key + "/" + row.id);
  const fields = [key === "outcomes" && row.proposed_work, row.court, row.applicants, row.issue, row.later_outcome, row.group_type];
  if (fields.some(Boolean)) {
    const box = disclosure(cell, t("Details", "Détails"));
    for (const [i, label] of ["Proposal", "Court", "Applicants or moving parties", "Question", "What followed", "Group type"].entries()) {
      if (fields[i]) {
        const item = add(box, "div");
        add(item, "strong", label + " · ");
        item.append(fields[i]);
      }
    }
    if (active) box.open = true;
  }
  if (active) detail.open = true;
}
function showSource(r, code) {
  const card = add(results, "article", "", "source-entry");
  const meta = add(card, "div", "", "record-meta");
  add(meta, "strong", projects[r.pid]);
  meta.append(" · " + r.date + (r.citations.length ? t(" · Cited in article", " · Cité dans l’article") : ""));
  const title = add(card, "h2", r.title);
  title.lang = /^(Le |La |Les |Mémoire |Projet |Décret |Loi |Rapport |Motifs )/.test(r.title) ? "fr" : "en";
  add(card, "div", r.publisher, "record-meta");
  add(card, "p", r.intro).lang = "en";
  const controls = add(card, "div", "", "result-tools");
  link(controls, t("Read original document", "Lire le document original"), r.url);
  const match = r.parts.find(([id]) => id === code);
  const mainId = (match || r.parts[0])[0];
  link(controls, "#" + mainId, "#" + mainId).className = "reference";
  const excerpts = disclosure(card, t("Passages and verification", "Extraits et vérification") + " (" + r.parts.length + ")");
  for (const [id, loc, quote] of [...r.parts].sort((a, b) => Number(b[0] === code) - Number(a[0] === code))) {
    const part = add(excerpts, "section", "", id === code ? "highlight" : "");
    link(part, id, "#" + id).className = "reference";
    part.append(" · " + loc);
    const page = loc.match(/PDF pp?\.\s*(\d+)/i);
    if (page && !r.url.includes("#")) link(part, t("Open page ", "Ouvrir la page ") + page[1], r.url + "#page=" + page[1]).className = "page-link";
    if (quote) add(part, id === "D529" ? "p" : "blockquote", id === "D529" ? "Table transcription · " + quote : quote);
    for (const extra of r.extra || []) {
      if (extra.source_id !== id) continue;
      const marker = add(part, "div", extra.id + " · " + extra.locator, "record-meta");
      const pin = extra.locator.match(/PDF p\.\s*(\d+)/i);
      if (pin && !r.url.includes("#")) link(marker, t("Open page ", "Ouvrir la page ") + pin[1], r.url + "#page=" + pin[1]).className = "page-link";
      add(part, "blockquote", extra.excerpt);
    }
    add(part, "div", r.checks[id], "record-meta").lang = "en";
  }
  add(excerpts, "div", (r.retrieved ? t("Retrieved ", "Consulté le ") + r.retrieved + " · " : "") + "SHA-256 " + r.sha, "reference");
  if (match) excerpts.open = true;
  const use = disclosure(card, t("How I used this source", "Utilisation de cette source"));
  const labels = new Set(r.uses.map(u => u[0]));
  const caveat = labels.has("Group action") || labels.has("Request")
    ? t("Submissions document a position. Check the decision and its reasons before attributing the outcome to a group.",
        "Une intervention établit une position. Consultez la décision et ses motifs avant d’attribuer le résultat à un groupe.")
    : labels.has("Forecast")
      ? t("These scenarios depend on assumptions about prices and markets.", "Ces scénarios reposent sur des hypothèses de prix et de marché.")
      : t("This entry can be one of several records supporting the finding. Check the linked passages in context.",
          "Plusieurs documents peuvent étayer un même résultat. Consultez les passages dans leur contexte.");
  add(use, "p", caveat, "record-meta");
  for (const [label, name, n, key, text, ids] of r.uses) {
    const section = add(use, "section");
    link(section, label + " · " + key, report + (n ? "data/" + name + ".csv" : "methods.md#bill-c-39"));
    add(section, "div", text).lang = "en";
    add(section, "div", ids.join(", "), "reference");
  }
  const related = disclosure(card, t("Related findings", "Résultats associés"));
  for (const [name, ids] of Object.entries(r.related)) {
    const group = add(related, "div", "", "reference-list");
    add(group, "b", tableNames[name]);
    for (const id of ids) link(group, id, "../data/#" + name + "/" + id);
  }
  for (const [label, url, section] of r.citations) {
    const line = add(related, "div");
    link(line, t("Article", "Article"), "../#" + section);
    line.append(" · ");
    link(line, label, url);
  }
  if (!related.querySelector("a")) {
    link(related, t("Supporting tables and methods", "Tableaux et méthodes"), report + "methods.md");
  }
}

const useNames = {
  "Cited in article": "Cité dans l’article", "Project outcome": "Résultat du projet",
  "Group action": "Intervention", "Ruling": "Décision", "Request": "Demande",
  "Evidence review": "Examen des preuves", "Forecast": "Prévision",
  "Alberta comparison": "Comparaison en Alberta", "Participation costs": "Frais de participation",
  "Legislation": "Législation",
};
if (tables) {
  for (const key of Object.keys(tables)) option(dataset, key, tableNames[key]);
  const tally = stage => tables.outcomes.filter(r => r.stage === stage).length;
  const built = tally("entered service"), closed = tally("operating mill closed");
  const stopped = tables.outcomes.length - built - closed;
  el("finding").textContent = t(
    "I examined " + tables.outcomes.length + " projects that drew objections. Governments, regulators, courts, a tribunal and developers stopped " + stopped + " proposals. Two pipelines entered service and one mill closed. Choose a dataset to see what happened and who was involved.",
    "J’ai examiné " + tables.outcomes.length + " projets qui ont suscité des objections. Les gouvernements, les organismes de réglementation, les tribunaux et les promoteurs ont mis fin à " + stopped + " propositions. Deux pipelines sont entrés en service et une usine a fermé. Choisissez un tableau pour examiner les faits.");
  el("reviewed").textContent = t(
    "Checked " + reviewed + " · 943 references, including 803 case passages. Automated checks and separate AI reviews cannot establish causation on their own. No independent human peer review.",
    "Vérification du " + reviewed + " · 943 références, dont 803 extraits. Les contrôles automatisés et les examens distincts par IA ne prouvent pas à eux seuls un lien de causalité. Aucun examen indépendant par des pairs humains.");
} else {
  option(dataset, "", t("All records", "Tous les documents"));
  for (const [key, label] of Object.entries(useNames)) option(dataset, key, t(key, label));
}
if (fr) {
  const note = document.createElement("p");
  note.textContent = "Les données et les notes de recherche sont en anglais.";
  note.className = "record-meta";
  el("filters").before(note);
}
const labels = {
  original: t("Study order", "Ordre de l’étude"), project: t("Project", "Projet"),
  newest: t("Newest first", "Plus récents"), oldest: t("Oldest first", "Plus anciens"),
  name: t("Name", "Nom"), evidence: t("Evidence rating", "Cote de preuve"),
};
function selectors() {
  const data = tables ? tables[dataset.value] : records;
  const keys = [...new Set(data.map(r => r.project_id || r.pid))];
  const previous = project.value;
  project.replaceChildren();
  option(project, "", t("All projects", "Tous les projets"));
  for (const key of keys.sort((a,b) => projects[a].localeCompare(projects[b]))) option(project, key, projects[key]);
  if (keys.includes(previous)) project.value = previous;
  const oldSort = sort.value;
  sort.replaceChildren();
  const order = ["original", "project", "name"];
  if (data[0].date) order.push("newest", "oldest");
  if (dataset.value === "mechanisms") order.push("evidence");
  for (const key of order) option(sort, key, labels[key]);
  if (order.includes(oldSort)) sort.value = oldSort;
}
function matchesRole(r) {
  if (!dataset.value) return true;
  if (dataset.value === "Cited in article") return r.citations.length > 0;
  return r.uses.some(u => u[0] === dataset.value);
}
const searchable = new WeakMap();
function searchText(row) {
  if (!searchable.has(row)) {
    const fields = tables ? Object.values(row) : [projects[row.pid], row.pid, row.title, row.originalTitle, row.publisher, row.date,
      row.intro, row.parts, row.uses, row.citations, ...(row.extra || []).map(e => Object.values(e))];
    searchable.set(row, normalize(fields.flat(3).join(" ")));
  }
  return searchable.get(row);
}
function compare(a, b) {
  const name = r => r.organization || r.title || r.group || r.judges || r.decision_maker || r.provision || r.project;
  const projectName = r => projects[r.pid || r.project_id];
  if (sort.value === "name") return name(a).localeCompare(name(b));
  if (sort.value === "project") return projectName(a).localeCompare(projectName(b));
  if (sort.value === "evidence") return b.classification.localeCompare(a.classification);
  const date = r => r.date.match(/\d{4}-\d{2}(?:-\d{2})?/)?.[0] || r.date.match(/^\d{4}$/)?.[0];
  if (!date(a) || !date(b)) return Number(!date(a)) - Number(!date(b));
  return date(a).localeCompare(date(b)) * (sort.value === "newest" ? -1 : 1);
}
let filtered, shown, body;
function nextPage(code) {
  const page = filtered.slice(shown, shown + 20);
  for (const row of page) {
    if (tables) showRow(body, row, row.id === code);
    else showSource(row, code);
  }
  shown += page.length;
  more.hidden = shown >= filtered.length;
}
function render(code = "") {
  const terms = normalize(query.value.trim()).split(/\s+/);
  const data = tables ? tables[dataset.value] : records;
  filtered = data.filter(r => {
    if (code) return tables ? r.id === code : r.parts.some(p => p[0] === code);
    return (tables || matchesRole(r)) && (!project.value || (r.project_id || r.pid) === project.value)
      && terms.every(term => searchText(r).includes(term));
  });
  if (sort.value !== "original") filtered.sort(compare);
  const count = filtered.length;
  el("total").textContent = count ? count + t(" of ", " sur ") + data.length : t("No matches", "Aucun résultat");
  results.replaceChildren();
  shown = 0;
  if (tables) {
    el("scope").textContent = scopes[dataset.value];
    const download = el("download");
    download.href = root + "data/" + dataset.value + ".csv";
    download.textContent = t("Download full CSV", "Télécharger le CSV complet");
    const table = add(results, "table");
    table.setAttribute("aria-label", tableNames[dataset.value]);
    const tr = add(add(table, "thead"), "tr");
    const first = data[0].organization || data[0].group ? t("Group", "Groupe") :
      data[0].provision ? t("Provision", "Disposition") : t("Project", "Projet");
    for (const heading of [first, t("Record", "Faits"), t("Evidence", "Preuves")]) add(tr, "th", heading).scope = "col";
    body = add(table, "tbody");
  }
  nextPage(code);
  if (!count) add(results, "p", t("Try another keyword or clear the filters.", "Essayez un autre mot ou effacez les filtres."));
}
function fromLink() {
  if (location.hash === "#filters" && dataset.options.length && project.options.length) return;
  el("filters").reset();
  const [key, row] = location.hash.slice(1).split("/");
  if (tables && Object.hasOwn(tables, key)) dataset.value = key;
  selectors();
  const id = tables ? row : key;
  const exists = tables ? tables[dataset.value].some(r => r.id === id) : records.some(r => r.parts.some(p => p[0] === id));
  if (exists) query.value = id;
  render(exists ? id : "");
  if (exists) results.scrollIntoView();
}
function update() {
  const code = query.value.trim().toUpperCase();
  const ref = !tables && records.some(r => r.parts.some(p => p[0] === code));
  const hash = tables ? "#" + dataset.value : "";
  if (location.hash !== hash) history.replaceState(null, "", location.pathname + location.search + hash);
  render(ref && !project.value && !dataset.value ? code : "");
}
el("filters").onsubmit = e => e.preventDefault();
dataset.onchange = () => { query.value = ""; selectors(); update(); };
project.onchange = () => { query.value = ""; update(); };
query.oninput = update;
sort.onchange = update;
el("clear").onclick = () => {
  el("filters").reset();
  selectors();
  update();
  query.focus();
};
more.onclick = () => nextPage("");
window.addEventListener("hashchange", fromLink);
fromLink();
