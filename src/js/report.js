// The source library and external bookmarks use the original English fragments
// in both editions. Keep those targets outside the new table of contents.
const projectBookmarks = {
  introduction: ["abstract"],
  "what-happened-to-the-17-projects": [
    "key-findings", "data-sources", "results", "nine-proposals-stopped-by-public-authorities",
    "ministers-quebecs-cabinet-and-the-alberta-energy-regulator-refused-six-proposals",
    "three-withdrawals-and-two-cancellations", "five-developer-withdrawals",
    "two-pipelines-and-a-mill", "energy-east", "grassy-mountain",
  ],
  "who-opposed-the-projects-and-why": [
    "who-supported-or-opposed-these-projects", "support-and-opposition", "statistical-methods",
  ],
  "how-did-opponents-influence-decisions": [
    "when-did-an-objection-stop-a-project",
    "two-courts-and-ontarios-environmental-review-tribunal-overturned-three-approvals",
    "responsibility-for-the-14-outcomes", "objections-that-influenced-decisions", "kincardine",
  ],
  "why-did-northern-gateway-and-trans-mountain-end-differently": [
    "why-did-two-pipeline-rulings-end-differently", "northern-gateway", "trans-mountain",
  ],
  "what-would-bill-c-39-change": ["bill-c-39"],
  conclusion: ["disclosures"],
};

export function renderReport(markdownIt, text, repo, translations, directory = "") {
  const source = "https://github.com/casruta/" + repo + "/blob/main/" + directory;
  const raw = "https://raw.githubusercontent.com/casruta/" + repo + "/main/" + directory;
  // Keep the same deep links in both languages. Only translate exact source matches.
  const headings = Array.from(text.matchAll(/^#{2,6} +(.+)$/gm), match => match[1]);
  let pending = false;
  if (translations) {
    text = text.split(/\r?\n/).map(line => {
      if (Object.hasOwn(translations, line)) return translations[line];
      if (/[a-z]/i.test(line) && !/^<\/?details>$/.test(line)) pending = true;
      return line;
    }).join("\n");
  }
  const heading = text.match(/^# +(.+)\r?\n/);
  if (!heading || !text.slice(heading[0].length).trim()) throw Error("Incomplete README");
  const md = markdownIt({ html: false });
  const ids = new Set();
  md.core.ruler.after("inline", "github-links", ({ tokens }) => {
    for (const [i, token] of tokens.entries()) {
      if (token.type === "heading_open") {
        const slug = (headings.shift() || tokens[i+1].content).toLowerCase().trim()
          .replace(/[^\p{L}\p{N} _-]/gu, "").replaceAll(" ", "-");
        let id = slug;
        for (let n = 1; ids.has(id); n++) id = slug + "-" + n;
        ids.add(id);
        token.attrSet("id", id);
      }
      for (const child of token.children || []) {
        const image = child.type === "image";
        if (!image && child.type !== "link_open") continue;
        const attr = image ? "src" : "href";
        const url = child.attrGet(attr);
        // In the article, open the matching browsable table. The original CSV
        // remains available in the README and from the table's download link.
        const table = directory === "reports/projects/" && !image &&
          url?.match(/^data\/clean\/([a-z]+)\.csv$/);
        if (table) {
          child.attrSet(attr, "data/#" + table[1]);
          continue;
        }
        if (url && !/^(#|\/\/|[a-z][\w+.-]*:)/i.test(url)) {
          const base = image ? raw : url.endsWith("/") ? source.replace("/blob/", "/tree/") : source;
          child.attrSet(attr, new URL(url, base).href);
        }
        if (image) {
          child.attrSet("loading", "lazy");
          child.attrJoin("class", "report-chart");
        }
      }
    }
  });
  // Allow only the README's disclosure elements, with no attributes or raw HTML.
  let body = md.render(text.slice(heading[0].length))
    .replace(/<p>&lt;details&gt;\s*&lt;summary&gt;([^<>]+)&lt;\/summary&gt;<\/p>/g, "<details><summary>$1</summary>")
    .replace(/<p>&lt;\/details&gt;<\/p>/g, "</details>");
  if (directory === "reports/projects/") {
    // Relative URLs keep the article and its research pages in the same language.
    const tools = translations
      ? '<nav class="research-mobile" aria-label="Documents de recherche"><a href="data/">Données</a><a href="sources/">Sources</a></nav>'
      : '<nav class="research-mobile" aria-label="Research material"><a href="data/">Data</a><a href="sources/">Sources</a></nav>';
    body = body.replace(/<h2 id="([^"]+)">/g, (heading, slug) => {
      const nav = slug === "what-happened-to-the-17-projects" ? tools : "";
      const aliases = projectBookmarks[slug] || [];
      return nav + heading + aliases.map(id => `<span id="${id}"></span>`).join("");
    });
    // Style parenthetical references, including the punctuation. Leave ordinary
    // inline links and accessible data downloads at the surrounding text size.
    body = body.replace(/\(<a href="https:[^"]+">[^<]*\b\d{4}[^<]*<\/a>(?:\s*[,;·]\s*<a href="https:[^"]+">[^<]+<\/a>)*\)/g,
      '<span class="citation">$&</span>');
  }
  if (pending) body = "<p><em>Certains passages récemment modifiés sont encore en anglais.</em></p>" + body;
  return body;
}
