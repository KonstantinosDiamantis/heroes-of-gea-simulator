"""Read-only checks on frozen v0.3 inputs. Opening hands are observations, not matches."""
import hashlib
import itertools
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "results"
CARDS = ROOT / "Cards V3.md"
RULES = ROOT / "Heroes_of_Gea_Final_Rulebook_v0.3.md"
DECKS = HERE / "inputs/Decks.md"
SECTIONS = {"Faction Structures": "structure", "Playable Artwork Cards": "unit",
            "Faction Spells": "spell", "Faction Tower / Loadout Cards": "tower"}
DAMAGE = "Normal Damage|Splash Damage|Burst Damage|Pierce Damage|Ramp Damage|Ramp-Up Damage|Poison Damage|Zap Damage|Magic Damage|Electric Damage|Inferno Beam|Rapid Single|Spawn Pressure|Split Damage".split("|")
TYPES = "Ground Melee|Ground Ranged|Flying Melee|Flying Ranged".split("|")
ROLES = "Tank MiniTank Wincondition Support Swarm Distraction(Bait) Tankkiller Pressure Fighter Building Siege Mage Marksman".split() + ["Light Spell", "Heavy Spell"]


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def records(path, is_deck=False):
    sec = current = None
    for line, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        h = re.fullmatch(r"(#+) (.+)", raw)
        if h:
            depth, name = len(h[1]), h[2].strip()
            if depth == 2:
                sec = name
            current = None
            kind = "deck" if is_deck else SECTIONS.get(sec)
            if kind and depth == (4 if kind == "unit" else 3):
                current = {"name": name, "line": line, "kind": kind, "slots": []}
                yield current
        elif current is not None:
            slot = re.fullmatch(r"(\d+)\. (.+)", raw) if is_deck else None
            if slot:
                current["slots"].append((line, slot[2].split(" | ")))
            elif ":" in raw:
                key, value = raw.split(":", 1)
                current[key] = value.strip()


def main():
    OUT.mkdir(exist_ok=True)
    cards, decks = list(records(CARDS)), list(records(DECKS, True))
    rules = RULES.read_text(encoding="utf-8-sig")
    tests = []

    def check(suite, case, passed, **details):
        tests.append(dict(suite=suite, case=case, passed=bool(passed), **details))

    by_name = {c["name"]: c for c in cards}
    counts = Counter(c["kind"] for c in cards)
    check("catalog", "unique names", len(by_name) == len(cards))
    check("catalog", "expected card pool", counts == dict(unit=135, tower=16, spell=16, structure=16), actual=counts)
    check("library", "368 uniquely named decks", len({d["name"] for d in decks}) == len(decks) == 368)
    expected_rarity = ["common", "uncommon", "epic", "legendary", "myth", "divine"]
    for kind, expected in [("unit", [30,27,24,27,20,7]), ("spell",[4,3,3,3,2,1]), ("structure",[4,3,3,3,2,1])]:
        freqs = Counter(c.get("Rarity") for c in cards if c["kind"] == kind)
        check("catalog", kind+" rarities", freqs == dict(zip(expected_rarity, expected)), actual=freqs)
    for name in ("spell","structure"):
        check("catalog", name+" one per tower faction", sorted(c["Φατρία"] for c in cards if c["kind"]==name) == sorted(c["name"] for c in cards if c["kind"]=="tower"))
    effects = defaultdict(lambda: defaultdict(list))
    for c in cards:
        tower = c["kind"] == "tower"
        required = ["Faction Ability","Starting Land","Tower Stats"] if tower else ["Ability","Synergy","Interaction","Force","Stats","Land","Rarity"]
        missing = [k for k in required if not c.get(k)]
        check("fields", c["name"], not missing and (not tower or "Rarity" not in c), line=c["line"], missing=missing)
        check("taxonomy", c["name"], c.get("Damage Type") in DAMAGE and c.get("Type") in TYPES and all(r.strip() in ROLES for r in c.get("Role","").split("/")), line=c["line"])
        if not tower:
            for field in ("Ability","Synergy","Interaction"):
                effect = c.get(field, "").split("*:",1)[-1].strip()
                effects[field][effect].append(c["name"])
    for field in ("Ability","Synergy"):
        for value,names in effects[field].items():
            check("distinct-"+field, names[0], len(names)==1, names=names, text=value if len(names)>1 else None)
    glossary = rules.partition("## Damage Types")[2].partition("## Keywords")[0]
    headers = set(re.findall(r"^### (.+)$",glossary,re.M))
    for damage in DAMAGE:
        check("glossary", damage, damage in headers, cards=sum(c["Damage Type"]==damage for c in cards))
    for faction,land,ability in re.findall(r"^\| ([^|]+?) \| \+1 (Order|Magic|Tech) \| (.+?) \|$", rules,re.M):
        tower=by_name[faction]
        printed=tower["Faction Ability"].partition("game start. ")[2]
        check("tower-reference", faction, tower["Starting Land"]==land+" +1" and printed==ability,
              card=printed,rulebook=ability,line=tower["line"])
    summary, usage, profiles, examples = [], Counter(), [], {}
    for d in decks:
        n = d["name"]
        names = [s[0] for _,s in d["slots"]]
        known = all(a in by_name and by_name[a]["kind"]!="tower" for a in names)
        check("deck-shape",n,len(names)==len(set(names))==10 and known and d["Tower"] in by_name and by_name[d["Tower"]]["kind"]=="tower",line=d["line"])
        if len(set(names))!=10 or len(names)!=10 or not known:
            continue
        usage.update(names)
        profiles.append((n,set(names)))
        pool = [by_name[a] for a in names]
        force = [int(c["Force"]) for c in pool]
        for (line,cols), c in zip(d["slots"],pool):
            check("slot-force", n+" / "+c["name"], cols[2]==f"Force {c['Force']}",line=line,cardline=c["line"],printed=cols[2],actual=c["Force"])
            check("slot-role", n+" / "+c["name"], cols[3]==c["Role"],line=line,printed=cols[3],actual=c["Role"])
            check("slot-stats", n+" / "+c["name"], cols[4].strip()==c["Stats"],line=line,printed=cols[4],actual=c["Stats"])
        avg=sum(force)/10
        check("deck-average",n,abs(avg-float(d["Average Force"]))<0.001,line=d["line"],actual=avg,printed=d["Average Force"])
        tower_land = by_name[d["Tower"]]["Starting Land"].split()[0]
        req = [c["Land"].split(" / ") for c in pool]
        if any(set(rr)-{"Order","Magic","Tech"} for rr in req):
            raise ValueError(f"Unknown land: {req}")
        row=dict(name=n, line=d["line"], tower=d["Tower"], actual_average=avg, hands=0)
        # R1 resource gate only: no mulligan, targets, triggered effects or play sequencing.
        for mode in ("AND","OR"):
            eligible=[(rr==[tower_land] if mode=="AND" else tower_land in rr) and f<=8 for rr,f in zip(req,force)]
            hist=Counter()
            for hand in itertools.combinations(range(10),5):
                k=sum(eligible[i] for i in hand)
                hist[k]+=1
                if not k:
                    examples.setdefault((n,mode),[names[i] for i in hand])
            expected=math.comb(10-sum(eligible),5)
            check("enumeration-control", n+" "+mode, sum(hist.values())==252 and hist[0]==expected)
            row[mode]={"cards_passing_gate":sum(eligible),"histogram":dict(sorted(hist.items())),
                       "zero":hist[0],"example":examples.get((n,mode))}
        row["hands"]=252
        summary.append(row)
    overlaps=Counter(len(a & b) for (_,a),(_,b) in itertools.combinations_with_replacement(profiles,2))
    unused = [c["name"] for c in cards if c["kind"]!="tower" and not usage[c["name"]]]
    totals={mode:sum(r[mode]["zero"] for r in summary) for mode in ("AND","OR")}
    repeat={f:[{"text":v,"cards":ns} for v,ns in groups.items() if len(ns)>1] for f,groups in effects.items()}
    save("deck-openings.json",summary)
    save("repeated-effects.json",repeat)
    save("inclusion.json",{"counts":{c["name"]:usage[c["name"]] for c in cards if c["kind"]!="tower"},"unused":unused,"deck_pair_card_overlap":overlaps})
    (OUT/"checks.jsonl").write_text("".join(json.dumps(t,ensure_ascii=False)+"\n" for t in tests),encoding="utf-8")
    stats={}
    for s in sorted({t["suite"] for t in tests}):
        group=[t for t in tests if t["suite"]==s]
        stats[s]={"pass":sum(t["passed"] for t in group),"fail":sum(not t["passed"] for t in group)}
    info=dict(sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (CARDS,RULES,DECKS,HERE/"inputs/playtest-prompt.txt")},
              conditional_hands=sum(r["hands"] for r in summary),zero_gate=totals,
              worst={m:sorted([(r[m]["zero"],r["name"]) for r in summary],reverse=True)[:5] for m in totals},
              all_locked={m:sum(r[m]["zero"]==252 for r in summary) for m in totals},
              pair_profiles=sum(overlaps.values()),unrepresented=len(unused),multi_land=sum(" / " in c.get("Land","") for c in cards),
              duplicates={f:len(groups) for f,groups in repeat.items()},glossary_extra=sorted(headers-set(DAMAGE)),checks=stats,
              passes=sum(t["passed"] for t in tests),failures=sum(not t["passed"] for t in tests),matches=0)
    save("summary.json",info)
    print(json.dumps(info,ensure_ascii=True))


if __name__=="__main__":
    main()
