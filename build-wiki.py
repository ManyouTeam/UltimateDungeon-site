"""Build the two static documentation trees from the site's Markdown sources."""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
BOOKS = {
    "docs": ("en", "Documentation", "Search documentation", "On this page", "More chapters"),
    "cn_docs": ("zh-CN", "中文文档", "搜索文档全文", "本页目录", "其他章节"),
}


def route(book, path):
    filename = "index.html" if path.name == "README.md" else path.with_suffix(".html").name
    return Path(book) / path.with_name(filename)


def relative(source, target):
    return quote(Path(os.path.relpath(target, source.parent)).as_posix(), safe="/")


def markdown(source):
    source = re.sub(r'(?m)^\{% hint style="(\w+)" %\}\s*$', r'<blockquote class="wiki-hint wiki-hint-\1">\n', source)
    source = re.sub(r'(?m)^\{% endhint %\}\s*$', '\n</blockquote>\n', source)
    source = re.sub(r'(?m)^\{% file src="([^"]+\.mp4)" %\}\s*$',
                    r'<video controls preload="none" src="\1"></video>\n', source)
    source = re.sub(r'(?m)^\{% file src="([^"]+)" %\}\s*$', r'[\1](<\1>)\n', source)
    return source


def render_markdown(sources):
    command = r"""
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
$result = foreach ($item in ([Console]::In.ReadToEnd() | ConvertFrom-Json)) {
    (ConvertFrom-Markdown -InputObject $item).Html
}
ConvertTo-Json -InputObject @($result) -Compress
"""
    result = subprocess.run(["pwsh", "-NoProfile", "-Command", command],
                            input=json.dumps(sources), text=True, encoding="utf-8",
                            stdout=subprocess.PIPE, check=True)
    return json.loads(result.stdout)


def sidebar(groups, current, search_label, search_index):
    parts = [f'<label class="wiki-search">{html.escape(search_label)}'
             f'<input type="search" data-wiki-index="{search_index}" autocomplete="off"></label>'
             '<div class="wiki-results" hidden><p role="status"></p><ul></ul></div>']
    for label, links in groups:
        active = any(path == current for _, path, _ in links)
        parts.append(f'<details class="wiki-group"{" open" if active else ""}>'
                     f'<summary>{html.escape(label)}</summary><ul>')
        for title, path, depth in links:
            selected = ' aria-current="page"' if current == path else ""
            indent = ' class="nested"' if depth else ""
            parts.append(f'<li{indent}><a href="{relative(current, path)}"{selected}>{html.escape(title)}</a></li>')
        parts.append('</ul></details>')
    return "".join(parts)


def anchor_key(value):
    return "".join(char for char in value.casefold() if char.isalnum())


def search_sections(page, title, book, current):
    url = relative(Path(book) / "search-index.js", current)
    section = title
    segment = url
    paragraphs = []
    for node in page.find_all(recursive=False):
        if node.name in {"h2", "h3", "h4"} and node.has_attr("id"):
            if paragraphs:
                yield [segment, title, section, " ".join(paragraphs)]
            section = node.get_text(" ", strip=True)
            segment = f'{url}#{quote(node["id"])}'
            paragraphs = []
        else:
            paragraphs.append(" ".join(node.get_text(" ", strip=True).split()))
    if paragraphs:
        yield [segment, title, section, " ".join(paragraphs)]


def render_header(template, current, home, book, other):
    header = BeautifulSoup(template, "html.parser").header
    for link in header.select("a[href]"):
        href = link["href"]
        if urlsplit(href).scheme or urlsplit(href).netloc:
            continue
        if link.has_attr("data-language-switch"):
            link["href"] = relative(current, other)
        elif href.startswith("#"):
            preference = "en" if book == "docs" else "zh"
            link["href"] = f"{relative(current, home)}?lang={preference}{href}"
        else:
            link["href"] = relative(current, Path(href))
            if href == f"{book}/index.html":
                link["aria-current"] = "location"
    for image in header.select("img[src]"):
        image["src"] = relative(current, Path(image["src"]))
    return header


def build(output):
    sources = {(book, path.relative_to(ROOT / book)): path
               for book in BOOKS for path in sorted((ROOT / book).rglob("*.md"))}
    rendered = render_markdown([markdown(path.read_text(encoding="utf-8-sig")) for path in sources.values()])
    pages = {key: BeautifulSoup(body, "html.parser") for key, body in zip(sources, rendered, strict=True)}
    headings = {key: {tag["id"] for tag in page.select("[id]")} for key, page in pages.items()}
    heading_keys = {}
    for key, page in pages.items():
        aliases = defaultdict(set)
        for tag in page.select("h1[id], h2[id], h3[id], h4[id], h5[id], h6[id]"):
            aliases[anchor_key(tag.get_text())].add(tag["id"])
            aliases[anchor_key(tag["id"])].add(tag["id"])
        heading_keys[key] = aliases
    assets = defaultdict(list)
    referenced_assets = set()
    missing = set()

    def copy_asset(path, book):
        referenced_assets.add(path.relative_to(ROOT).as_posix())
        size = path.stat().st_size
        data = path.read_bytes()
        for previous in assets[size]:
            if (output / previous).read_bytes() == data:
                return previous
        filename = path.relative_to(ROOT / book).as_posix().removeprefix(".gitbook/")
        dest = Path("wiki-files") / book / filename
        (output / dest).parent.mkdir(parents=True, exist_ok=True)
        (output / dest).write_bytes(data)
        assets[size].append(dest)
        return dest

    def fragment_for(key, fragment):
        if not fragment or unquote(fragment) in headings[key]:
            return fragment
        matches = heading_keys[key].get(anchor_key(unquote(fragment)), ())
        if len(matches) == 1:
            return quote(next(iter(matches)))
        missing.add((str(Path(key[0]) / key[1]), f"#{unquote(fragment)}"))
        return fragment

    def resolve(book, path, value):
        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc:
            return value
        if not parsed.path:
            return f"#{fragment_for((book, path), parsed.fragment)}" if parsed.fragment else value
        local = (ROOT / book / path.parent / unquote(parsed.path)).resolve()
        target_book = next((candidate for candidate in BOOKS if local.is_relative_to(ROOT / candidate)), None)
        if not target_book:
            missing.add((str(Path(book)/path), value))
            return value
        target_path = local.relative_to(ROOT / target_book)
        if local.is_dir():
            target_path /= "README.md"
        key = (target_book, target_path)
        fragment = parsed.fragment
        if key in pages:
            dest = route(*key)
            fragment = fragment_for(key, fragment)
        elif local.is_file() and local.suffix.lower() in {".jpg", ".jpeg", ".png", ".svg", ".webp", ".mp4", ".zip", ".yml", ".yaml", ".json"}:
            dest = copy_asset(local, target_book)
        else:
            missing.add((str(Path(book)/path), value))
            return value
        return urlunsplit(("", "", relative(route(book, path), dest), parsed.query, fragment))

    def groups(book):
        title = "Start here" if book == "docs" else "从这里开始"
        ordered = [(title, [])]
        listed = set()
        summary = sources[(book, Path("SUMMARY.md"))].read_text(encoding="utf-8-sig")
        for line in summary.splitlines():
            if line.startswith("## "):
                ordered.append((line[3:], []))
            link = re.match(r'^([ \t]*)[*-] \[(.+)\]\(([^)]+)\)', line)
            if link:
                depth, label, link_path = link.groups()
                path = Path(unquote(link_path))
                if (book, path) in pages:
                    listed.add(path)
                    ordered[-1][1].append((label, route(book, path), bool(depth)))
        extra = []
        for key, page in pages.items():
            name, path = key
            if name == book and path not in listed and path.name != "SUMMARY.md":
                heading = page.find('h1')
                extra.append((heading.get_text(" ", strip=True) if heading else path.stem, route(book,path), False))
        if extra:
            ordered.append((BOOKS[book][-1], extra))
        return ordered

    navigation = {book: groups(book) for book in BOOKS}
    home_pages = {"docs": Path("en.html"), "cn_docs": Path("index.html")}
    headers = {book: str(BeautifulSoup((output / home).read_text(encoding="utf-8"), "html.parser").header)
               for book, home in home_pages.items()}
    search_entries = {book: [] for book in BOOKS}
    for (book, path), page in pages.items():
        current = route(book, path)
        lang, label, search, index_label, _ = BOOKS[book]
        counterpart = "cn_docs" if book == "docs" else "docs"
        other = route(counterpart, path if (counterpart, path) in pages else Path("README.md"))
        header = render_header(headers[book], current, home_pages[book], book, other)
        heading = page.find("h1")
        title = heading.get_text(" ", strip=True) if heading else path.stem
        if path.name != "SUMMARY.md":
            search_entries[book].extend(search_sections(page, title, book, current))
        for tag in page.select("a[href], img[src], video[src], source[src]"):
            attr = "href" if tag.name == "a" else "src"
            tag[attr] = resolve(book, path, tag[attr])
            if tag.name == "img":
                tag["loading"] = "lazy"
        for table in page.select("table"):
            table.wrap(page.new_tag("div", attrs={"class":"wiki-table", "tabindex":"0"}))
        outline = "".join(f'<li><a href="#{quote(tag["id"])}">{html.escape(tag.get_text(" ", strip=True))}</a></li>'
                          for tag in page.select("h2[id], h3[id]"))
        on_page = (f'<details class="wiki-outline"><summary>{index_label}</summary><ul>{outline}</ul></details>'
                   if outline else "")
        body = f'''<!doctype html>
<html lang="{lang}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · UltimateDungeon</title>
<link rel="icon" href="{relative(current, Path("icon.png"))}">
<link rel="stylesheet" href="{relative(current, Path("style.css"))}?v=setup-1">
<link rel="stylesheet" href="{relative(current, Path("wiki.css"))}">
<script src="{relative(current, Path("wiki.js"))}" defer></script>
<body class="wiki-page">
{header}
<div class="wiki-layout">
  <details class="wiki-sidebar" open><summary>{label}</summary><nav aria-label="{label}">{sidebar(navigation[book],current,search,relative(current, Path(book) / "search-index.js"))}</nav></details>
  <main class="wiki-main">{on_page}<article class="wiki-article">{page}</article></main>
</div>
</body>
</html>'''
        dest = output / current
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text("\n".join(line.rstrip() for line in body.splitlines()) + "\n", encoding="utf-8")
    for book, entries in search_entries.items():
        data = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
        (output / book / "search-index.js").write_text(f"window.udSearchIndex = {data};\n", encoding="utf-8")
    for page, link in sorted(missing):
        print(f"Unresolved: {page} -> {link}")
    print(f"Rendered {len(pages)} chapters and {sum(map(len, assets.values()))} document assets.")
    if missing:
        raise SystemExit(1)
    return referenced_assets


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--asset-manifest", type=Path, help="Write the source paths of referenced assets")
    args = parser.parse_args()
    destination = ROOT / "dist"
    if destination.resolve() != destination:
        raise SystemExit("Build output must be a directory inside the website checkout.")
    with tempfile.TemporaryDirectory(prefix=".site-build-", dir=ROOT) as temp:
        output = Path(temp) / "dist"
        shutil.copytree(ROOT / "site", output)
        referenced = build(output)
        if destination.exists():
            shutil.rmtree(destination)
        output.replace(destination)
    if args.asset_manifest:
        args.asset_manifest.write_text(json.dumps(sorted(referenced), ensure_ascii=False), encoding="utf-8")
