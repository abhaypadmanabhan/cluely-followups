"""Turn `cluely sessions get <id> --json` into follow-up tasks. Stdlib only.

    cluely sessions get "$ID" --json | python3 followups.py
    python3 followups.py fixtures/synthetic-session.json --json

Input shape comes from the open-source cluely-cli (cmd/sessions_get.go):
{id, title, summary, attendees[{email}], transcript[{relativeMs, role, text}]}.
The role strings the real API sends are unverified; roles are treated as opaque labels.
"""
import json
import re
import sys

DUE = re.compile(
    r"\b(by |on |before |after )?((?:next )?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|tomorrow|today|tonight|end of (?:day|week)|the pull request merges)\b",
    re.I,
)
COMMIT = re.compile(r"\b(i'll|i will|i can|let me|action item for me)\b", re.I)
REQUEST = re.compile(r"\b(can you|could you|would you|please)\b", re.I)
OPEN_Q = re.compile(r"^(?:one question:\s*)?(do we|should we|are we|is it|can we)\b.*\?$", re.I)


def load(raw: str) -> dict:
    data = json.loads(raw)
    if isinstance(data, dict) and "transcript" not in data and isinstance(data.get("json"), dict):
        data = data["json"]  # the RPC envelope, if the CLI passes it through
    if not isinstance(data, dict) or not isinstance(data.get("transcript"), list):
        raise ValueError("no transcript in input (is the session finished?)")
    return data


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+", text) if s.strip()]


def extract(session: dict) -> list[dict]:
    roles = list(dict.fromkeys(t["role"] for t in session["transcript"]))
    tasks = []
    for t in session["transcript"]:
        for s in sentences(t["text"]):
            due = DUE.search(s)
            when = due.group(0).strip() if due else None
            base = {"at_ms": t.get("relativeMs"), "who": t["role"], "quote": s, "due": when}
            if OPEN_Q.search(s):
                tasks.append({**base, "kind": "open_question", "owner": None})
            elif COMMIT.search(s):
                tasks.append({**base, "kind": "commitment", "owner": t["role"]})
            elif REQUEST.search(s):
                others = [r for r in roles if r != t["role"]]
                tasks.append({**base, "kind": "request", "owner": others[0] if len(others) == 1 else None})
    return tasks


def render(session: dict, tasks: list[dict]) -> str:
    out = [f"# Follow-ups: {session.get('title') or session.get('id', 'session')}", ""]
    if not tasks:
        return "\n".join(out + ["No follow-ups found.", ""])
    for kind, head in (("commitment", "Promised"), ("request", "Asked of someone"), ("open_question", "Still open")):
        rows = [t for t in tasks if t["kind"] == kind]
        if rows:
            out += [f"## {head}", ""]
            for t in rows:
                owner = f" [{t['owner']}]" if t["owner"] else ""
                due = f" (due: {t['due']})" if t["due"] else ""
                out.append(f"- [ ]{owner} {t['quote']}{due}")
            out.append("")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    paths = [a for a in argv if not a.startswith("--")]
    raw = open(paths[0], encoding="utf-8").read() if paths else sys.stdin.read()
    try:
        session = load(raw)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"followups: {e}", file=sys.stderr)
        return 1
    tasks = extract(session)
    print(json.dumps(tasks, indent=2) if as_json else render(session, tasks))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
