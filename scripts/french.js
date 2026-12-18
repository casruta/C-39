import { JSDOM } from "jsdom";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import site from "../src/_data/site.js";

function save(file, content) {
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, content);
}

// The English register disambiguates judgments in the same PDF by page.
// Retain those exact links and use Parliament's French editions for the bill.
function translateSources(payload, body) {
  const data = JSON.parse(payload.textContent);
  const byUrl = new Map();
  for (const record of data.records) {
    if (record.pid === "C39") {
      if (record.parts[0][0].endsWith("-FR")) byUrl.set(record.url, record);
    } else {
      for (const [, url] of record.citations) byUrl.set(new URL(url).href, record);
    }
    record.citations = [];
  }
  let section;
  for (const node of JSDOM.fragment(body).querySelectorAll("h2, .citation a")) {
    if (node.tagName === "H2") {
      section = node.id;
      continue;
    }
    const record = byUrl.get(node.href);
    if (!record || !section) throw Error("Unmatched French citation " + node.href);
    record.citations.push([node.textContent, node.href, section]);
  }
  payload.textContent = JSON.stringify(data).replaceAll("<", "\\u003c");
}

function translatePage(page, labels, reports) {
  const report = reports.get(site.url + page.url);
  const dom = new JSDOM(page.content);
  const doc = dom.window.document;
  doc.documentElement.lang = "fr";
  const url = site.url + "/fr" + page.url;
  const translate = text => {
    const key = text.trim();
    return labels.has(key) ? text.replace(key, () => labels.get(key)) : text;
  };
  const walker = doc.createTreeWalker(doc.body, dom.window.NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode;
    if (!node.parentElement.closest(".post-content, script, .languages")) node.data = translate(node.data);
  }
  for (const attr of ["aria-label", "placeholder", "data-search", "title", "content"]) {
    for (const element of doc.querySelectorAll("[" + attr + "]")) {
      element.setAttribute(attr, translate(element.getAttribute(attr)));
    }
  }
  doc.title = translate(doc.title.replace(/ \| casruta$/, "")) + " | casruta";
  doc.querySelector('link[rel="canonical"]').href = url;
  doc.querySelector('meta[property="og:url"]').content = url;
  doc.querySelector('.languages [lang="en"]').removeAttribute("aria-current");
  doc.querySelector('.languages [lang="fr"]').setAttribute("aria-current", "page");
  for (const link of doc.querySelectorAll('a[href^="/"], link[type="application/atom+xml"]')) {
    if (link.hreflang !== "en" && !link.closest(".languages, .post-content")) link.href = "/fr" + link.getAttribute("href");
  }
  if (doc.querySelector('.research[data-view="sources"]')) {
    const parent = new URL("../", site.url + page.url).href;
    translateSources(doc.getElementById("research-payload"), reports.get(parent).body);
  }
  const article = doc.querySelector(".post-content");
  if (article) {
    if (report) article.innerHTML = report.body;
    else {
      article.lang = "en";
      article.insertAdjacentHTML("beforebegin", "<p>Cet article est disponible en anglais seulement.</p>");
    }
    const time = doc.querySelector("time");
    time.textContent = new Date(time.dateTime).toLocaleDateString("fr-CA", {
      timeZone: "UTC", year: "numeric", month: "long", day: "numeric"
    });
    const minutes = Math.max(1, Math.round(article.textContent.trim().split(/\s+/).length / 200));
    doc.querySelector(".read-time").textContent = "· " + minutes + " min de lecture";
    doc.querySelector(".share-copy").dataset.url = url;
    const share = new URL(doc.querySelector("a.share-btn").href);
    share.searchParams.set("text", doc.querySelector("h1").textContent);
    share.searchParams.set("url", url);
    doc.querySelector("a.share-btn").href = share.href;
  }
  const html = dom.serialize();
  dom.window.close();
  return html;
}

export function buildFrench({ results, dir }) {
  const labels = new Map(Object.entries(JSON.parse(readFileSync("translations/ui.fr.json", "utf8"))));
  const reports = new Map();
  const pages = results.filter(p => p.outputPath?.endsWith(".html"));
  for (const page of pages) {
    if (!page.data?.french) continue;
    const report = page.data.french;
    reports.set(site.url + page.url, report);
    const title = new JSDOM(page.content).window.document.querySelector("h1").textContent;
    labels.set(title, report.title);
  }
  const out = join(dir.output, "fr");
  for (const page of pages) {
    save(join(out, relative(dir.output, page.outputPath)),
      translatePage(page, labels, reports));
  }
  const feed = results.find(p => p.url === "/feed.xml");
  if (feed) {
    const dom = new JSDOM(feed.content, {contentType: "text/xml"});
    const doc = dom.window.document;
    doc.documentElement.setAttribute("xml:lang", "fr");
    const subtitle = doc.querySelector("subtitle");
    subtitle.textContent = labels.get(subtitle.textContent) || subtitle.textContent;
    for (const entry of doc.querySelectorAll("entry")) {
      const report = reports.get(entry.querySelector("id").textContent);
      if (!report) continue;
      entry.querySelector("title").textContent = report.title;
      entry.querySelector("content").textContent = report.body;
    }
    for (const el of doc.querySelectorAll("link")) el.setAttribute("href", el.getAttribute("href").replace(site.url, site.url + "/fr"));
    for (const el of doc.querySelectorAll("id")) el.textContent = el.textContent.replace(site.url, site.url + "/fr");
    save(join(out, "feed.xml"), dom.serialize());
  }
  const sitemap = results.find(p => p.url === "/sitemap.xml");
  if (sitemap) {
    const urls = pages.filter(p => p.url !== "/404.html").map(p => "<url><loc>" + site.url + "/fr" + p.url + "</loc></url>");
    save(sitemap.outputPath, sitemap.content.replace("</urlset>", urls.join("\n") + "\n</urlset>"));
  }
}
