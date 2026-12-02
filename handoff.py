"""Build a local, printable handoff from a single client's GAM delegate CSV."""
import argparse
import csv
from html import escape
from pathlib import Path


REQUIRED = {"User", "delegateAddress", "delegationStatus"}


def read_export(path, person, domains):
    sections = {"on_mailbox": [], "as_delegate": []}
    coverage = set()
    incomplete = 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        records = csv.DictReader(stream, strict=True)
        headers = records.fieldnames or []
        if not REQUIRED.issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError("Use a GAM delegate CSV with unique User, delegateAddress and delegationStatus columns.")
        for row in records:
            if None in row or any(row[k] is None for k in REQUIRED):
                raise ValueError(f"Malformed CSV record ending on line {records.line_num}.")
            owner, delegate, status = (row[k].strip() for k in ("User", "delegateAddress", "delegationStatus"))
            if owner and owner.rpartition("@")[2].casefold() not in domains:
                raise ValueError(f"Mailbox on line {records.line_num} is outside this client's declared domains.")
            if owner:
                coverage.add(owner.casefold())
            if not owner or not delegate:
                incomplete += 1
                continue
            entry = (records.line_num, owner, delegate, status or "(not reported)")
            if owner.casefold() == person:
                sections["on_mailbox"].append(entry)
            if delegate.casefold() == person:
                sections["as_delegate"].append(entry)
    return sections, len(coverage), incomplete


def table(rows):
    if not rows:
        return "<p>No matching row appeared in this export.</p>"
    header = "<tr><th>CSV line</th><th>Mailbox</th><th>Delegate</th><th>Reported status</th></tr>"
    body = "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>" for row in rows)
    return f"<table><thead>{header}</thead><tbody>{body}</tbody></table>"


def report(client, target, domains, data):
    sections, owners, incomplete = data
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mailbox delegation review · {escape(client)}</title>
<style>body{{max-width:52rem;margin:2rem auto;padding:0 1rem;color:#23343b;font:1rem/1.5 system-ui}}h1,h2{{line-height:1.16}}h2{{margin-top:1.8rem}}table{{border-collapse:collapse;width:100%;table-layout:fixed;font-size:.91rem}}th,td{{padding:.4rem;text-align:left;vertical-align:top;border-bottom:1px solid #bcc9c5;overflow-wrap:anywhere}}th:first-child{{width:3rem}}th{{background:#e6eeeb}}.entry{{border-bottom:1px solid #7d8b87;min-height:2rem}}@media print{{body{{margin:0;max-width:none}}tr{{break-inside:avoid}}thead{{display:table-header-group}}}}</style>
<main><h1>Mailbox delegation review</h1><p><strong>{escape(client)}</strong> · {escape(target)}</p>
<h2>Who appears on this person’s mailbox?</h2>{table(sections['on_mailbox'])}
<h2>Which mailboxes list this person as a delegate?</h2>{table(sections['as_delegate'])}
<h2>Coverage and handoff</h2>
<p>The export contains rows naming {owners} distinct mailbox owner(s). Declared mailbox domains: {escape(', '.join(sorted(domains)))}. Rows missing a mailbox or delegate: {incomplete}.</p>
<p>An empty section can mean the export omitted a mailbox or a relationship. Aliases and group memberships are not expanded. Status is copied from the snapshot; compare it to a current authorized record before making a decision.</p>
<p class="entry">Export date and scope:</p><p class="entry">Review owner:</p><p class="entry">Decision or follow-up:</p></main></html>
"""


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("export", type=Path)
    cli.add_argument("--client", required=True, help="client label shown on the report")
    cli.add_argument("--person", required=True, help="primary email address to match")
    cli.add_argument("--mailbox-domain", action="append", required=True, help="allowed mailbox owner domain, repeat for multiple client domains")
    cli.add_argument("--output", required=True, type=Path, help="new HTML file")
    args = cli.parse_args()
    person = args.person.strip().casefold()
    domains = {s.strip().casefold() for s in args.mailbox_domain}
    local, sep, domain = person.rpartition("@")
    if not local or not sep or "@" in local or domain not in domains or not args.client.strip():
        cli.error("Supply a client label and a primary address in one of the declared mailbox domains.")
    if args.output.suffix.lower() != ".html":
        cli.error("Choose a new .html output file.")
    try:
        data = read_export(args.export, person, domains)
        document = report(args.client, person, domains, data)
        with args.output.open("x", encoding="utf-8") as out:
            out.write(document)
    except (OSError, ValueError, csv.Error) as exc:
        cli.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
