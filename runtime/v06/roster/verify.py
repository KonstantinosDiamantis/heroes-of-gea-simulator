"""Verify sources, listings and the constrained minimum. --generate refreshes reports."""

import argparse
import re
from collections import Counter
from itertools import combinations
from math import ceil

if __package__:
    from . import source_audit as source
    from .eligibility import EVIDENCE, RULES, decide
    from .rosters import CARDS, FACTIONS, KITS, ROTATIONS, TOWERS
else:
    import source_audit as source
    from eligibility import EVIDENCE, RULES, decide
    from rosters import CARDS, FACTIONS, KITS, ROTATIONS, TOWERS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def opening(faction, deck, *, without_spells=False):
    accessible = {n for n in deck if (not without_spells or CARDS[n]["kind"] != "spell") and CARDS[n]["force"] <= 8 and
                  TOWERS[faction]["starting_land"] in CARDS[n]["lands"]}
    return sum(bool(accessible.intersection(hand)) for hand in combinations(deck, 5))


def partner_links():
    # Exact canonical names in the effect BODY (not the title or counterplay).
    # Review exceptions where a full name in the body is NOT an allied deck card.
    generated = {
        ("Mogndun War-Elephant", "Klink and Krank"),  # carried bodies
        ("Vorgka, Mother of Curses", "Skit Lizardrider"),  # summoned bodies
        ("Velmora Gravewhisper", "The Coral Trinity"),  # summoned bodies
    }
    found = set()
    patterns = {n: re.compile(r"(?<!\w)" + re.escape(n) + r"(?!\w)", re.I) for n in CARDS}
    for owner, card in CARDS.items():
        _, separator, body = card["synergy"].partition(")*: ")
        require(separator, f"unparsed synergy: {owner}")
        for partner, pattern in patterns.items():
            if owner != partner and pattern.search(body):
                found.add((owner, partner))
    require(generated <= found, "generated-body exceptions changed")
    links = {edge: "body" for edge in found - generated}
    # Shortened names in effect text; or a title names a partner that actually
    # meets the body's condition. A title alone (e.g. Gravecall Shield) is not enough.
    for a, b, quote, provenance in (
        ("Ayemon", "Hoplites team", "Με Hoplites", "short name in body"),
        ("Ossivar, King of Ashen Bones", "The Hollow Legion", "Hollow Legion push", "short name in body"),
        ("Aldric Crownwall", "Thalios Hookbearer", "Thalios Hookbearer Electric Damage Shell", "title + Hook Pull"),
        ("Mogndun War-Elephant", "Grumbo Ironbelly", "Grumbo Ironbelly Spear Wall", "title + ranged Overcharge Shot"),
        ("Grumbo Ironbelly", "Mogndun War-Elephant", "Mogndun War-Elephant Battery", "title + printed Tank"),
        ("Cethrax Darkmantis", "Nevran Frosthorn", "Double Nevran Frosthorn Lane", "title + printed Tankkiller"),
    ):
        require(quote in CARDS[a]["synergy"] and b in CARDS, f"named link changed: {a} / {b}")
        links[a, b] = provenance
    return links


def validate():
    require((source.HERE / "_printed.py").read_text(encoding="utf-8") == source.data_module(),
            "frozen data differs from hash-verified originals")
    require(Counter(c["kind"] for c in CARDS.values()) == {"unit": 135, "structure": 16, "spell": 16},
            "wrong playable population")
    require(tuple(KITS) == tuple(TOWERS) == tuple(RULES) == FACTIONS, "faction ordering drift")
    require(tuple(f for f, _ in ROTATIONS.values()) == FACTIONS and len(FACTIONS) == 16,
            "rotations must use all 16 Towers in order")
    base = set().union(*KITS.values())
    missing = CARDS.keys() - base
    require(len(base) == 67 and len(missing) == 100, "baseline should omit 100")
    require(len(ROTATIONS) == max(len(TOWERS), ceil(len(missing) / 8)), "not minimal")
    require(len({frozenset(d) for d in [*KITS.values(), *(d for _, d in ROTATIONS.values())]}) == 32,
            "repeated deck")
    for f, deck in [*KITS.items(), *ROTATIONS.values()]:
        require(len(deck) == len(set(deck)) == 10 and set(deck) <= CARDS.keys(), f"{f}: illegal deck")
        require([CARDS[n]["kind"] for n in deck] == ["structure", "spell"] + ["unit"] * 8,
                f"{f}: wrong support pair")
        require(all(CARDS[n]["faction"] == f for n in deck[:2]), f"{f}: off-faction support")
        require(opening(f, deck) == 252, f"{f}: resource-bricked opening hand")
    require(missing <= set().union(*(d for _, d in ROTATIONS.values())), "incomplete rotations")
    for f, deck in ROTATIONS.values():
        require(opening(f, deck, without_spells=True) == 252, f"{f}: opening relies on spell targets")
        require(any(decide(f, n, CARDS, TOWERS)[0] != (0, 0) for n in deck) == (f != "Trollenheim"),
                f"{f}: missing Tower demonstration or new Trollenheim ruling")
    for group in EVIDENCE.values():
        for n, (field, quote) in group.items():
            require(quote in CARDS[n][field], f"{n}: missing printed evidence: {quote}")
    for f, (selector, delta, _, _) in RULES.items():
        require(f"τα {selector} " in TOWERS[f]["faction_ability"], f"{f}: selector differs from card")
        stat = "Attack" if delta == (1, 0) else "Health"
        require(TOWERS[f]["faction_ability"].endswith(f"+1 {stat}."), f"{f}: wrong stat")
    links = partner_links()
    for a, b in links:
        require(any(a in d and b in d for _, d in ROTATIONS.values()), f"uncovered named link: {a} / {b}")
    return missing, links


def roster_report(missing, links):
    out = ["# Verified roster and partner listing", "",
           "16 original table kits; 16 additional rotation decks. Each line is in deck order. "
           "First two cards are the matching Structure and Spell. The Tower is separate. "
           "Bold marks a playable absent from the entire original table-kit union.", "",
           "Every listed deck passes all 252 five-card opening hands for at least one card's "
           "8-Force / starting-Land gate. Every rotation also passes without counting its spell. "
           "This is not a target, timing or combat simulation.", "",
           "## Decks", ""]
    for label, (f, deck) in ROTATIONS.items():
        out += [f"### {f} (starting {TOWERS[f]['starting_land']})", "",
                "**Table:** " + "; ".join(KITS[f]) + ".", "",
                f"**{label}:** " + "; ".join(f"**{n}**" if n in missing else n for n in deck) + ".", ""]
    out += ["## Named partner witnesses", "",
            f"All {len(links)} distinct directed, reviewed links occur in the rotations. "
            "Alternatives in one effect count as separate possible partners; these are neither "
            "distinct effect activations nor a claim about all unnamed role/marker synergies. "
            "Each row gives the first rotation witness.", "",
            "| Synergy owner | Printed synergy | Partner | Evidence | Deck |", "|---|---|---|---|---|"]
    for (a, b), proof in sorted(links.items()):
        label = next(l for l, (_, d) in ROTATIONS.items() if a in d and b in d)
        out.append(f"| {a} | {CARDS[a]['synergy'].split(' *(')[0]} | {b} | {proof} | {label} |")
    out += ["", "## All 167 playable cards", "",
            "First kit and first rotation containing each exact card name. A dash means absent from that pool.",
            "", "| Card | Kind | Printed faction | First table | First rotation |", "|---|---|---|---|---|"]
    for n, c in CARDS.items():
        table = next((f for f, d in KITS.items() if n in d), "-")
        rot = next((l for l, (_, d) in ROTATIONS.items() if n in d), "-")
        out.append(f"| {n} | {c['kind']} | {c['faction']} | {table} | {rot} |")
    return "\n".join(out) + "\n"


def tower_report():
    out = ["# Verified printed Tower decisions", "",
           "All 167 playables evaluated for every Tower. Matches list the field or reviewed "
           "self-evidence; review candidates receive no provisional buff. Other cards have no "
           "qualifying evidence or meet an explicit exclusion under the policy in README.md.", "",
           "| Tower | Printed selector | Attack | Health | Match | Review | No |",
           "|---|---|---:|---:|---:|---:|---:|"]
    details = []
    for f, (selector, delta, _, _) in RULES.items():
        yes, review = [], []
        for n, card in CARDS.items():
            d, reason, evidence = decide(f, card, CARDS, TOWERS)
            if d != (0, 0):
                yes.append(f"- **{n}**: {evidence}")
            elif reason:
                review.append(f"- **{n}**: {reason}")
        out.append(f"| {f} | {selector} | {delta[0]} | {delta[1]} | {len(yes)} | {len(review)} "
                   f"| {len(CARDS) - len(yes) - len(review)} |")
        details += ["", f"## {f}", "", TOWERS[f]["faction_ability"], "", "Confirmed:", "",
                    *(yes or ["- No confirmed champion."]), "", "Needs adjudication:", "",
                    *(review or ["- None identified."])]
    return "\n".join(out + details) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    missing, links = validate()
    for name, report in (("VERIFIED.md", roster_report(missing, links)), ("TOWERS.md", tower_report())):
        path = source.HERE / name
        if args.generate:
            path.write_bytes(report.encode("utf-8"))
        else:
            require(path.read_text(encoding="utf-8") == report, f"stale {name}")
    for path, digest in source.SOURCE_HASHES.items():
        print(digest, path)
    print(f"16 kits + 16 rotations: 67 + {len(missing)} = 167 playable; "
          f"{len(links)} directed named links; 32 x 252 accessible hands; 16 x 167 eligibility checks.")


if __name__ == "__main__":
    main()
