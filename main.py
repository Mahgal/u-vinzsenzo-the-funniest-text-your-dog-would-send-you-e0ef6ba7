"""The Funniest Text Your Dog Would Send You.

Draft thinking, kept with the entry. The brief wants a laugh first,
then a believable dog voice built from concrete dog concerns, then a
fresh premise. Squirrel and mailman jokes are the stock shelf, so the
dog's emergency is domestic and escalating: it has done its one job
(stare at the door) perfectly, for six hours, and the house is being
lost to the cat anyway.

First draft: "Please come home. I have been staring at the door for
six hours and the cat just learned how to open the fridge." The bones
were right but it stopped at the reveal. The revision adds the dog's
own verdict as the last sentence, "We are losing the house", because
a dog would absolutely frame a cat opening the fridge as a territorial
defeat requiring reinforcements, and the flat military tone against
the fridge is where the laugh lives. "Please come home" stays as the
opener: dogs do not do small talk, they do urgent loyalty.

Gate: 1 to 160 characters, one line. The audit layer (--selftest /
--audit) re-derives length, anchors, sentence shape and a SHA-256
digest twice and demands identical results. No network, no clock, no
randomness, standard library only.
"""

import hashlib
import json
import os
import sys

LINE = (
    "Please come home. I have been staring at the door for six long hours "
    "and the cat just learned how to open the fridge. "
    "We are losing the house."
)
LIMIT = 160
ANCHORS = ("come home", "staring at the door", "cat", "fridge", "losing the house")


def entry_line() -> str:
    """Return the text, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one line"
    assert "\r" not in line, "entry must not contain a carriage return"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def word_stats(line: str) -> dict:
    """Word-level shape a human can sanity-check against the line."""
    words = line.split()
    stripped = [w.strip(".,;:!?\"'") for w in words]
    lengths = [len(w) for w in stripped if w]
    return {
        "words": len(words),
        "longest_word": max(lengths),
        "shortest_word": min(lengths),
        "average_word_len": round(sum(lengths) / len(lengths), 2),
        "unique_words": len({w.lower() for w in stripped if w}),
    }


def sentence_profile(line: str) -> dict:
    """Three beats: plea, evidence, verdict. No beat may move."""
    parts = [p.strip() for p in line.split(".") if p.strip()]
    return {
        "sentences": len(parts),
        "sentence_chars": [len(p) for p in parts],
        "first_sentence": parts[0],
        "last_sentence": parts[-1],
    }


def punctuation_profile(line: str) -> dict:
    """Deadpan periods only; a dog in crisis does not use exclamation."""
    return {
        "periods": line.count("."),
        "commas": line.count(","),
        "exclamations": line.count("!"),
        "ends_with_period": line.endswith("."),
    }


def anchor_check(line: str) -> dict:
    """Door, cat, fridge, losing the house: all must survive."""
    return {anchor: (anchor in line) for anchor in ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of the entry's shape and anchors."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "is_ascii": line.isascii(),
        "utf8_bytes": len(line.encode("utf-8")),
    }
    report.update(word_stats(line))
    report.update(sentence_profile(line))
    report.update(punctuation_profile(line))
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a joke anchor went missing"
    # Revision pass invariants: plea first, verdict last, no shouting.
    assert report_a["sentences"] == 3
    assert report_a["first_sentence"] == "Please come home"
    assert report_a["last_sentence"] == "We are losing the house"
    assert report_a["exclamations"] == 0
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR (default /output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = "output"
        os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
