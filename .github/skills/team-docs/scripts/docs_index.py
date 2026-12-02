#!/usr/bin/env python3
"""Indice y extractor de la documentacion del equipo (Docs/).

Solo libreria estandar: corre en Windows, macOS y Linux sin instalar nada.

    python .github/skills/team-docs/scripts/docs_index.py list
    python .github/skills/team-docs/scripts/docs_index.py toc Docs/PLAN-EQUIPO.html
    python .github/skills/team-docs/scripts/docs_index.py show Docs/PLAN-EQUIPO.html#contrato
    python .github/skills/team-docs/scripts/docs_index.py search "publicacion automatica"
    python .github/skills/team-docs/scripts/docs_index.py check
"""

from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
DOC_MAP = Path(__file__).resolve().parents[1] / "reference" / "doc-map.md"

SECTION_RE = re.compile(r'<section\b[^>]*\bid="([^"]+)"', re.IGNORECASE)
H2_RE = re.compile(r"<h2[^>]*>(.*?)</h2>", re.IGNORECASE | re.DOTALL)
TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
MD_HEADING_RE = re.compile(r"^(#{1,3})\s+(?:<a\b[^>]*></a>\s*)*(.*)$")
MD_BOLD_HEADING_RE = re.compile(r"^\*\*(?:RF\s+\d+\.\d+[^*]*|Épica\s+\d+[^*]*)\*\*\s*$")
CHECK_ANCHOR_RE = re.compile(r"`#([a-z0-9][a-z0-9-]*)`")
CHECK_EXISTS_RE = re.compile(r"\|\s*`([^`]+)`\s*\|[^|]*\|\s*\u2705")
NUMBER_BADGE_RE = re.compile(r'(?is)<span\s+class="n"[^>]*>.*?</span>')
EYEBROW_RE = re.compile(r'(?is)<p\s+class="eyebrow"[^>]*>.*?</p>')
BODY_START_RE = re.compile(r"^(?:\d|RF\s*\d|Épica\b|Epica\b)", re.IGNORECASE)

BLOCK_TAGS = r"p|div|section|h[1-6]|tr|table|ul|ol|main|header|footer|nav|li|pre|thead|tbody"


def setup_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def strip_inline(text: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", text)).strip()


def strip_md(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\\([.\-_*#])", r"\1", text)
    text = re.sub(r"\*\*|__|`", "", text)
    return html.unescape(text).strip()


def clean_html_title(fragment: str) -> str:
    return strip_inline(NUMBER_BADGE_RE.sub("", fragment))


def slugify(text: str) -> str:
    cleaned = re.sub(r"\\([.\-_*])", r"\1", text)
    cleaned = re.sub(r"[*`]|(?<!\w)_|_(?!\w)", "", cleaned)
    return re.sub(r"[^a-z0-9]+", "-", normalize(cleaned)).strip("-")


def display(path: Path) -> str:
    for base in (Path.cwd(), REPO_ROOT):
        try:
            return path.resolve().relative_to(base.resolve()).as_posix()
        except ValueError:
            continue
    return path.as_posix()


def html_to_text(fragment: str) -> str:
    text = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", fragment)
    text = re.sub(r"(?is)<!--.*?-->", " ", text)
    text = NUMBER_BADGE_RE.sub("", text)
    text = EYEBROW_RE.sub("", text)
    text = re.sub(r"(?i)<li[^>]*>", "- ", text)
    text = re.sub(r"(?i)</(td|th)>\s*", " | ", text)
    text = re.sub(r"(?i)<br\s*/?>", "\n", text)
    text = re.sub(rf"(?i)</({BLOCK_TAGS})>", "\n", text)
    text = re.sub(r"(?i)<h[1-6][^>]*>", "\n", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text).replace("\xa0", " ")

    lines: list[str] = []
    blank = False
    for raw_line in text.splitlines():
        line = re.sub(r"[ \t]+", " ", raw_line).strip()
        line = re.sub(r"(?:\s*\|\s*)+$", "", line)
        if not line:
            if not blank and lines:
                lines.append("")
            blank = True
            continue
        blank = False
        lines.append(line)
    return "\n".join(lines).strip()


@dataclass
class Section:
    anchor: str
    title: str
    start: int
    end: int
    start_line: int
    end_line: int
    source: Path
    html: bool
    _text: str | None = field(default=None, repr=False)

    @property
    def text(self) -> str:
        if self._text is None:
            raw = self.source.read_text(encoding="utf-8", errors="replace")[self.start : self.end]
            self._text = html_to_text(raw) if self.html else raw.strip()
        return self._text


def line_at(raw: str, offset: int) -> int:
    return raw.count("\n", 0, offset) + 1


def html_sections(path: Path, raw: str) -> list[Section]:
    """Secciones por <section id="...">; si no hay, por <h2>."""
    found = [(m.group(1), m.start(), m.end()) for m in SECTION_RE.finditer(raw)]

    if found:
        main_end = raw.find("</main>")
        sections: list[Section] = []
        for index, (anchor, start, end) in enumerate(found):
            if index + 1 < len(found):
                body_end = found[index + 1][1]
            else:
                body_end = main_end if main_end > end else len(raw)
            heading = H2_RE.search(raw, start, body_end)
            title = clean_html_title(heading.group(1)) if heading else anchor
            sections.append(
                Section(anchor, title, start, body_end, line_at(raw, start), line_at(raw, body_end), path, True)
            )
        return sections

    headings = list(H2_RE.finditer(raw))
    sections = []
    for index, match in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(raw)
        title = clean_html_title(match.group(1))
        sections.append(
            Section(slugify(title), title, match.start(), end, line_at(raw, match.start()), line_at(raw, end), path, True)
        )
    return sections


def markdown_headings(lines: list[str]) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    for line_index, line in enumerate(lines):
        match = MD_HEADING_RE.match(line)
        if match and match.group(2).strip():
            headings.append((line_index, match.group(2)))
            continue
        if MD_BOLD_HEADING_RE.match(line.strip()) and headings:
            headings.append((line_index, line.strip()))
    return headings


def sections_of_markdown(path: Path) -> list[Section]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines(keepends=True)

    offsets: list[int] = []
    running = 0
    for line in lines:
        offsets.append(running)
        running += len(line)

    headings = markdown_headings(lines)
    # El SRS exportado desde Google Docs repite el titulo del documento como h1:
    # se descarta todo lo anterior a la primera seccion numerada.
    first_body = next(
        (i for i, (_, title) in enumerate(headings) if BODY_START_RE.match(strip_md(title))), None
    )
    if first_body:
        headings = headings[first_body:]

    sections: list[Section] = []
    seen: dict[str, int] = {}
    for index, (line_index, title) in enumerate(headings):
        offset = offsets[line_index]
        end = offsets[headings[index + 1][0]] if index + 1 < len(headings) else len(raw)
        anchor = slugify(title)
        seen[anchor] = seen.get(anchor, 0) + 1
        if seen[anchor] > 1:
            anchor = f"{anchor}-{seen[anchor]}"
        sections.append(
            Section(
                anchor=anchor,
                title=title.strip(),
                start=offset,
                end=end,
                start_line=line_index + 1,
                end_line=line_index + 1 + raw[offset:end].count("\n"),
                source=path,
                html=False,
            )
        )
    return sections


def sections_of(path: Path) -> list[Section]:
    suffix = path.suffix.lower()
    if suffix in {".html", ".htm"}:
        return html_sections(path, path.read_text(encoding="utf-8", errors="replace"))
    if suffix in {".md", ".markdown"}:
        return sections_of_markdown(path)
    return []


def docs_dir(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    for candidate in (Path.cwd() / "Docs", REPO_ROOT / "Docs"):
        if candidate.is_dir():
            return candidate
    return Path.cwd() / "Docs"


def documents(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    allowed = {".html", ".htm", ".md", ".markdown"}
    return sorted(p for p in directory.rglob("*") if p.is_file() and p.suffix.lower() in allowed)


def resolve_target(target: str, directory: Path) -> tuple[Path, str | None]:
    path_part, _, anchor = target.partition("#")
    path = Path(path_part)
    if not path.is_absolute():
        for candidate in (path, directory / path, REPO_ROOT / path):
            if candidate.exists():
                path = candidate
                break
    if not path.exists():
        raise SystemExit(f"No existe el documento: {path_part}")
    return path, (anchor or None)


def locate_file(argument: str, directory: Path) -> Path:
    path = Path(argument)
    if path.is_absolute() or path.exists():
        return path
    candidate = directory / path
    return candidate if candidate.exists() else path


def describe(section: Section) -> str:
    return f"{section.anchor}  |  {strip_md(section.title)}  |  {display(section.source)}#L{section.start_line}"


def cmd_list(args: argparse.Namespace) -> int:
    directory = docs_dir(args.docs_dir)
    files = documents(directory)
    if not files:
        print(f"No encontre documentos en {display(directory)}")
        return 1
    print(f"Documentos en {display(directory)}:")
    for path in files:
        raw = path.read_text(encoding="utf-8", errors="replace")
        title = ""
        if path.suffix.lower() in {".html", ".htm"}:
            match = TITLE_RE.search(raw)
            title = strip_inline(match.group(1)) if match else ""
        if not title:
            for line in raw.splitlines():
                if line.startswith("#"):
                    title = strip_md(line.lstrip("#"))
                    break
        print(f"  {display(path):<34} {path.stat().st_size / 1024:>7.1f} KB  {strip_md(title)}")
    return 0


def cmd_toc(args: argparse.Namespace) -> int:
    directory = docs_dir(args.docs_dir)
    targets = [locate_file(item, directory) for item in args.document] if args.document else documents(directory)
    for path in targets:
        sections = sections_of(path)
        if not sections:
            print(f"{display(path)}: sin secciones indexables (use 'show' para leerlo entero)")
            continue
        print(f"\n{display(path)}")
        for section in sections:
            print(f"  {describe(section)}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    directory = docs_dir(args.docs_dir)
    path, anchor = resolve_target(args.target, directory)
    sections = sections_of(path)
    if not sections:
        print(path.read_text(encoding="utf-8", errors="replace"))
        return 0

    if anchor is None:
        if path.suffix.lower() in {".md", ".markdown"}:
            raw = path.read_text(encoding="utf-8", errors="replace")
            body_start = sections[0].start if sections else 0
            print(raw[body_start:].strip())
            return 0
        print(f"{display(path)} tiene {len(sections)} secciones. Indica una ancla, por ejemplo:")
        for section in sections[:3]:
            print(f"  docs_index.py show {display(path)}#{section.anchor}")
        return 0

    for section in sections:
        if section.anchor == anchor:
            print(f"== {display(section.source)}#{section.anchor}  (lineas {section.start_line}-{section.end_line}) ==")
            print(section.text)
            return 0

    print(f"No existe el ancla '{anchor}' en {display(path)}. Disponibles:")
    for section in sections:
        print(f"  {section.anchor}")
    return 1


def cmd_search(args: argparse.Namespace) -> int:
    directory = docs_dir(args.docs_dir)
    files = [locate_file(item, directory) for item in args.document] if args.document else documents(directory)
    query = normalize(args.query).strip()
    if not query:
        raise SystemExit("La busqueda esta vacia.")

    terms = [term for term in query.split() if term]
    meaningful = [term for term in terms if len(term) > 2] or terms

    results: list[tuple[int, Section, list[str]]] = []
    for path in files:
        for section in sections_of(path):
            haystack = normalize(section.text)
            if not all(term in haystack for term in meaningful):
                continue
            score = haystack.count(query) * 10 + sum(haystack.count(term) for term in meaningful)
            results.append((score, section, meaningful))

    if not results:
        print(f"Sin resultados para '{args.query}'.")
        return 1

    results.sort(key=lambda item: item[0], reverse=True)
    for _, section, matched in results:
        print(f"\n{describe(section)}")
        lines = section.text.splitlines()
        ranked = sorted(
            ((sum(normalize(line).count(term) for term in matched), index) for index, line in enumerate(lines)),
            reverse=True,
        )
        shown = 0
        for score, index in ranked:
            if score == 0 or shown >= args.context:
                break
            print(f"  > {lines[index][:220]}")
            shown += 1
        if shown == 0 and lines:
            print(f"  > {lines[0][:220]}")

    print(f"\n{len(results)} seccion(es) con coincidencias.")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    directory = docs_dir(args.docs_dir)
    files = documents(directory)
    if not files:
        print(f"No encontre documentos en {display(directory)}")
        return 1

    known = {path.resolve(): {s.anchor for s in sections_of(path)} for path in files}
    all_anchors = {anchor for anchors in known.values() for anchor in anchors}

    problems: list[str] = []
    unmapped: list[str] = []
    if not DOC_MAP.exists():
        problems.append(f"Falta el mapa: {display(DOC_MAP)}")
    else:
        map_text = DOC_MAP.read_text(encoding="utf-8", errors="replace")

        for anchor in sorted(set(CHECK_ANCHOR_RE.findall(map_text))):
            if anchor not in all_anchors:
                problems.append(f"doc-map.md cita '#{anchor}' pero ningun documento tiene esa ancla")

        for path_text in sorted(set(CHECK_EXISTS_RE.findall(map_text))):
            if not ((REPO_ROOT / path_text).exists() or (Path.cwd() / path_text).exists()):
                problems.append(f"doc-map.md marca como existente una ruta que falta: {path_text}")

        documented = set(CHECK_ANCHOR_RE.findall(map_text))
        for path in files:
            for anchor in sorted(known[path.resolve()] - documented):
                unmapped.append(f"{display(path)}#{anchor}")

    if unmapped:
        if args.verbose:
            for item in unmapped:
                print(f"INFO  seccion sin mencion en el mapa: {item}")
        else:
            print(f"INFO  {len(unmapped)} seccion(es) sin mencion en el mapa (--verbose para el detalle).")

    for problem in problems:
        print(f"FAIL  {problem}")
    if problems:
        print(f"\n{len(problems)} problema(s).")
        return 1

    covered = len(all_anchors) - len(unmapped)
    print(f"OK  {len(files)} documento(s) | {covered}/{len(all_anchors)} anclas mapeadas | sin referencias rotas.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Indice y extractor de la documentacion del equipo.")
    parser.add_argument("--docs-dir", help="carpeta de documentacion (por defecto Docs/)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="lista los documentos disponibles").set_defaults(func=cmd_list)

    toc = sub.add_parser("toc", help="indice de secciones de un documento")
    toc.add_argument("document", nargs="*", help="documento(s); por defecto todos")
    toc.set_defaults(func=cmd_toc)

    show = sub.add_parser("show", help="muestra una seccion como texto plano")
    show.add_argument("target", help="ruta[#ancla], por ejemplo Docs/PLAN-EQUIPO.html#contrato")
    show.set_defaults(func=cmd_show)

    search = sub.add_parser("search", help="busca un tema y muestra en que seccion esta")
    search.add_argument("query", help="texto a buscar (ignora acentos y mayusculas)")
    search.add_argument("document", nargs="*", help="documento(s); por defecto todos")
    search.add_argument("-c", "--context", type=int, default=3, help="lineas por seccion (default 3)")
    search.set_defaults(func=cmd_search)

    check = sub.add_parser("check", help="valida las anclas y rutas citadas en doc-map.md")
    check.add_argument("-v", "--verbose", action="store_true", help="lista cada seccion sin mapear")
    check.set_defaults(func=cmd_check)

    return parser


def main(argv: list[str] | None = None) -> int:
    setup_stdout()
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
