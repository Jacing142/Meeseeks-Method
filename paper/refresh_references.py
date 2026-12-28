"""Rebuild the report's visible bibliography from its citation IDs. Requires Pandoc."""

import argparse
import json
from pathlib import Path
import re
import subprocess


PAPER = Path(__file__).resolve().parent
HEADING = "## References"
CITATION = re.compile(r"\b[BM]\d{2}\b")


def read_bibliography():
    result = subprocess.run(
        ["pandoc", str(PAPER / "references.bib"), "--from=bibtex", "--to=csljson"],
        check=True, text=True, encoding="utf-8", capture_output=True,
    )
    return {work["id"]: work for work in json.loads(result.stdout)}


def author_line(work):
    authors = []
    for person in work["author"][:6]:
        given = person.get("given", "")
        initials = " ".join(
            "-".join(part[0] + "." for part in word.split("-") if part)
            for word in given.split()
        )
        authors.append(f"{person['family']}, {initials}".rstrip(", "))
    if len(work["author"]) > 6:
        return ", ".join(authors) + ", et al."
    if len(authors) > 1:
        return ", ".join(authors[:-1]) + " and " + authors[-1]
    return authors[0]


def format_reference(work):
    venue = work.get("container-title") or work["publisher"]
    details = f"*{venue}*"
    if work.get("volume"):
        details += f", **{work['volume']}**"
    if work.get("issue"):
        details += f"({work['issue']})"
    if work.get("page"):
        details += ", " + work["page"].replace("-", "–")
    year = work["issued"]["date-parts"][0][0]
    title = work["title"]
    punctuation = "" if title.endswith(("?", "!", ".")) else "."
    return (
        f"**{work['id']}.** {author_line(work)} ({year}). "
        f"[{title}]({work['URL']}){punctuation} {details}."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update report.md. Default: check it.")
    args = parser.parse_args()
    report = PAPER / "report.md"
    current = report.read_text(encoding="utf-8")
    marker = "\n" + HEADING + "\n"
    if current.count(marker) != 1:
        raise SystemExit("Expected a single final References section.")
    body, _ = current.split(marker)
    ids = sorted(set(CITATION.findall(body)))
    works = read_bibliography()
    unknown = set(ids) - works.keys()
    if unknown or not ids:
        raise SystemExit(f"Missing or unknown citation IDs: {sorted(unknown)}")
    expected = body + marker + "\n" + "\n\n".join(format_reference(works[key]) for key in ids) + "\n"
    if args.write:
        report.write_text(expected, encoding="utf-8")
    elif expected != current:
        raise SystemExit("References are out of date. Re-run with --write.")
    print(f"{len(ids)} cited works match references.bib.")


if __name__ == "__main__":
    main()
