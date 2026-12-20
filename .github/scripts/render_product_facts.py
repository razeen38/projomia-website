"""Render static product facts into existing site surfaces. No deployment build step."""
import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FACTS = json.loads((ROOT / "product-facts.json").read_text())
SITE = FACTS["website"]
APP_ID = SITE + "#app"
IPHONE = next(item for item in FACTS["platforms"] if item["id"] == "iphone")
STORE = IPHONE["storeUrl"]
SECTIONS = {
    "platforms": ("Platforms and availability", "المنصات والتوفر"),
    "features": ("Field workflows", "مهام الموقع"),
    "pricing": ("Pricing and accounts", "الأسعار والحسابات"),
    "collaboration": ("Team collaboration", "تعاون الفريق"),
    "aiIntegrations": ("AI integrations", "تكاملات الذكاء الاصطناعي"),
    "privacy": ("Privacy and data handling", "الخصوصية ومعالجة البيانات"),
    "limitations": ("Limitations", "القيود"),
}


def replace_region(html, name, value):
    start = f"<!-- {name}:start -->"
    end = f"<!-- {name}:end -->"
    before, marker, tail = html.partition(start)
    _, closing, after = tail.partition(end)
    if not marker or not closing:
        raise ValueError(f"Missing {name} markers")
    return f"{before}{start}\n{value}\n{end}{after}"


def json_ld(nodes):
    payload = json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False)
    return '<script type="application/ld+json">' + payload.replace("<", "\\u003c") + "</script>"


def software_application(lang):
    return {
        "@type": "SoftwareApplication",
        "@id": APP_ID,
        "name": FACTS["name"],
        "alternateName": IPHONE["storeName"],
        "url": SITE,
        "description": FACTS["description"][lang],
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": "Construction site documentation",
        "operatingSystem": f'iOS {IPHONE["minimumOSVersion"]} or later',
        "softwareVersion": IPHONE["version"],
        "downloadUrl": STORE,
        "installUrl": STORE,
        "sameAs": [STORE],
        "inLanguage": FACTS["languages"],
        "offers": {
            "@type": "Offer",
            "price": IPHONE["downloadPrice"]["amount"],
            "priceCurrency": IPHONE["downloadPrice"]["currency"],
            "url": STORE,
        },
        "audience": {"@type": "Audience", "audienceType": FACTS["audience"][lang]},
        "featureList": [
            item["name"][lang]
            for section in ("features", "collaboration")
            for item in FACTS[section]
        ] + [FACTS["aiIntegrations"][0]["name"][lang]],
        "publisher": {"@id": SITE + "#organization"},
        "subjectOf": {"@id": FACTS["evaluationUrl"][lang] + "#webpage"},
    }


def render_evaluation(html, lang):
    ar = lang == "ar"
    url = FACTS["evaluationUrl"][lang]
    title = re.search(r"<title>(.*?)</title>", html).group(1)
    description = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
    breadcrumbs = [
        ("الرئيسية" if ar else "Home", SITE + ("ar/" if ar else "")),
        ("تقييم Projomia" if ar else "Evaluate Projomia", url),
    ]
    nodes = [
        {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": description,
            "inLanguage": lang,
            "dateModified": FACTS["verifiedOn"],
            "isPartOf": {"@id": SITE + "#website"},
            "mainEntity": {"@id": APP_ID},
            "breadcrumb": {"@id": url + "#breadcrumbs"},
        },
        software_application(lang),
        {
            "@type": "BreadcrumbList",
            "@id": url + "#breadcrumbs",
            "itemListElement": [
                {"@type": "ListItem", "position": position, "name": label, "item": link}
                for position, (label, link) in enumerate(breadcrumbs, 1)
            ],
        },
    ]
    verified = "تم التحقق من المعلومات في" if ar else "Product facts checked"
    intro = f'<p class="promise">{escape(FACTS["description"][lang])}</p>\n'
    intro += f'<p>{verified} <time datetime="{FACTS["verifiedOn"]}">{FACTS["verifiedOn"]}</time>.</p>'
    contents = ["<ul>"]
    sections = []
    for key, labels in SECTIONS.items():
        label = labels[ar]
        contents.append(f'<li><a href="#{key}">{label}</a></li>')
        entries = []
        for item in FACTS[key]:
            detail = escape(item["detail"][lang])
            if item.get("storeUrl"):
                link = "صفحة App Store" if ar else "View App Store listing"
                detail += f' <a href="{escape(item["storeUrl"])}">{link}</a>.'
            entries.extend((f'<dt><strong>{escape(item["name"][lang])}</strong></dt>', f"<dd>{detail}</dd>"))
        sections.append("\n".join([f'<section aria-labelledby="{key}">',
                                   f'<h2 id="{key}">{label}</h2>', "<dl>", *entries, "</dl>", "</section>"]))
    contents.append("</ul>")
    nav_label = "محتويات دليل التقييم" if ar else "Evaluation topics"
    sections.insert(0, "\n".join([f'<nav aria-label="{nav_label}">', *contents, "</nav>"]))
    source_links = []
    for source in FACTS["evidence"].values():
        link = source["url"]
        if isinstance(link, dict):
            link = link[lang]
        source_links.append(f'<li><a href="{escape(link)}">{escape(source["label"][lang])}</a></li>')
    label = "المصادر والدعم" if ar else "Sources and support"
    facts_label = "ملف حقائق المنتج بصيغة JSON" if ar else "Product facts in JSON"
    email = escape(FACTS["contactEmail"])
    delete_url = "/ar/privacy/#delete-account" if ar else "/privacy/#delete-account"
    delete_label = "حذف حساب Team" if ar else "Team account deletion"
    sources = "\n".join([
        '<section aria-labelledby="sources">', f'<h2 id="sources">{label}</h2>', "<ul>",
        *source_links, f'<li><a href="{delete_url}">{delete_label}</a></li>', "</ul>",
        f'<p><a href="/product-facts.json">{facts_label}</a> · <a href="mailto:{email}">{email}</a></p>',
        "</section>",
    ])
    for name, value in (("schema", json_ld(nodes)), ("intro", intro),
                        ("facts", "\n".join(sections)), ("sources", sources)):
        html = replace_region(html, name, value)
    return html


def render_home(html, lang):
    pattern = r'<script type="application/ld\+json">(.*?)</script>'
    graph = json.loads(re.search(pattern, html, re.S).group(1))["@graph"]
    for index, node in enumerate(graph):
        if node["@id"] == APP_ID:
            graph[index] = software_application(lang)
        elif node.get("@type") == "WebSite":
            node["description"] = FACTS["description"][lang]
        elif node.get("@type") == "WebPage":
            node["description"] = FACTS["description"][lang]
    html = re.sub(pattern, lambda _: json_ld(graph), html, count=1, flags=re.S)
    tags = r'((?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*'
    return re.sub(tags, lambda match: match[1] + escape(FACTS["description"][lang]), html)


def render_llms(template):
    summary = [f'# {FACTS["name"]}', f'> {FACTS["positioning"]["en"]} {FACTS["description"]["en"]}',
               "", f'Product facts checked {FACTS["verifiedOn"]}.', "",
               "## Product evaluation",
               f'- [Evaluate Projomia]({FACTS["evaluationUrl"]["en"]})',
               f'- [تقييم Projomia]({FACTS["evaluationUrl"]["ar"]})',
               f'- [Authoritative product facts (JSON)]({SITE}product-facts.json)', ""]
    directories = template[template.index("## Start here"):template.index("## Platforms and availability")]
    summary.append(directories.rstrip())
    for section in ("platforms", "pricing", "collaboration", "aiIntegrations", "privacy", "limitations"):
        summary.extend(("", f"## {SECTIONS[section][0]}"))
        for item in FACTS[section]:
            summary.append(f'- {item["name"]["en"]}: {item["detail"]["en"]}')
    summary.extend(("", "## Contact", f'- {FACTS["contactEmail"]}'))
    return "\n".join(summary) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated content is stale")
    args = parser.parse_args()
    outputs = {}
    for lang, prefix in (("en", ROOT), ("ar", ROOT / "ar")):
        home = prefix / "index.html"
        evaluation = prefix / "product-evaluation/index.html"
        outputs[home] = render_home(home.read_text(), lang)
        outputs[evaluation] = render_evaluation(evaluation.read_text(), lang)
    llms = ROOT / "llms.txt"
    outputs[llms] = render_llms(llms.read_text())
    stale = [path for path, content in outputs.items() if path.read_text() != content]
    if args.check and stale:
        parser.exit(1, "Stale product facts: " + ", ".join(str(path.relative_to(ROOT)) for path in stale) + "\n")
    for path in stale:
        path.write_text(outputs[path])


if __name__ == "__main__":
    main()
