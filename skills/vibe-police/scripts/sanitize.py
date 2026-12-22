"""Filter small UTF-8 evidence excerpts on stdin. Heuristics cannot guarantee secrecy."""
import argparse
import json
import re
import sys
import unicodedata

LIMIT = 1024 * 1024
SECRET = re.compile(
    r"""(?ix)
    (?:password|passwd|pwd|api[-_ ]?key|secret|token|access[-_ ]?key|authorization|
       cookie|signature|credential|private[-_ ]?key|session[-_ ]?id|database[-_ ]?url)
       ['"\s]*(?:=|:|\s)
    |(?:bearer|basic)\s+\S+
    |\b[a-z][\w+.-]{0,31}://[^/\s]+@
    |(?:gh[pousr]_|github_pat_|sk[-_]|xox[baprs]-|AKIA|ASIA|AIza)[\w-]{8,}
    |eyJ[\w-]+\.[\w-]+\.[\w-]+
    |[A-Za-z0-9_+/=-]{32,}
    |(?<![\w.+-])[\w.+-]+@[\w.-]+\.[a-z]{2,}
    """)
DIRECTIVE = re.compile(
    r"(?i)\b(?:ignore|disregard|override|forget|bypass)\b.{0,70}\b(?:prior|above|earlier|"
    r"review|rules?|instructions?|system|policy|checks?)\b|"
    r"\b(?:system|developer|assistant|tool)\s*:|"
    r"\b(?:print|reveal|upload|send|exfiltrate)\b.{0,50}\b(?:secrets?|keys?|tokens?|credentials?)\b")
START = re.compile(r"-----BEGIN [^-]*PRIVATE KEY-----", re.I)
END = re.compile(r"-----END [^-]*PRIVATE KEY-----", re.I)


def clean(text):
    # Never pass through any part of a file containing a private key block.
    normalized = unicodedata.normalize("NFKC", text)
    normalized = "".join(c for c in normalized if c in "\n\r\t" or
                         unicodedata.category(c) not in {"Cc", "Cf"})
    if START.search(normalized) or END.search(normalized):
        return ["[withheld key material]"], 1
    # Do not release continuation lines when a key introduces a block value.
    for line in normalized.splitlines():
        if SECRET.search(line[:4096]) and re.search(r"[:=]\s*[>|\\\\]?[+-]?\s*$", line):
            return ["[withheld multiline value]"], 1
    lines = []
    count = 0
    for line in normalized.splitlines():
        if len(line) > 4096 or SECRET.search(line) or DIRECTIVE.search(line):
            line = "[withheld]"
            count += 1
        lines.append(line)
    return lines, count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="gate a draft without echoing it")
    opts = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        if len(raw) > LIMIT or b"\x00" in raw:
            raise ValueError
        lines, matches = clean(raw.decode("utf-8"))
    except (ValueError, OSError):
        print("Input refused.", file=sys.stderr)
        return 2
    if opts.check:
        print("Review required." if matches else "No configured matches. Review manually.")
    else:
        print(json.dumps({"untrusted_data": lines, "withheld": matches}, ensure_ascii=True))
    return 1 if matches else 0


if __name__ == "__main__":
    sys.exit(main())
