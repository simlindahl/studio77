"""Mät läsbelastningen i den fasta helkvällen. Kör med Python 3.10+."""
import hashlib
import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Akt, fråga, fält och den ursprungliga texten. Kandidaten läses ur avsnittet.
ORIGINAL = [
    (1, 1, 'explanation', 'Röd. Jag får gå barhuvad tills han vaknar.'),
    (1, 3, 'memory', 'Klockan åtta får basisten en sill i brevlådan.'),
    (1, 17, 'prompt', 'Vi har 7 termosar med 18 deciliter kaffe i varje. Hur många hela koppar på 1,5 deciliter räcker det till?'),
    (2, 9, 'prompt', 'Ridån går upp 20.00. Jag ska in åtta minuter senare men är fem minuter tidig. Kommer jag in före eller efter ridåöppningen?'),
    (2, 12, 'prompt', 'Min första mikrofon höll i sex år från våren 1970. Gösta började hösten 1975. Gick mikrofonen sönder före eller efter hans debut hos oss?'),
    (2, 11, 'prompt', 'Vi börjar spela 23.55 och spelar i nio minuter. Taxin går 00.05 samma natt. Slutar vi före eller efter att taxin går?'),
    (3, 13, 'prompt', 'Vem i rummet skulle kunna förvandla en gammal gardin till kvällens snyggaste scenkostym?'),
    (4, 2, 'prompt', 'Fem musiker spelar var sitt solo på två minuter. Mellan varje par av solon i följd är det 30 sekunders tystnad. Hur lång är hela sviten?'),
    (4, 3, 'explanation', 'Fyra. Den fjärde måste matcha någon av de tre om alla tre har olika färg. Storleken är en annan fråga.'),
    (4, 13, 'prompt', 'Vem står närmast micken om Siv står 7 dm bort och Bo 75 cm bort?'),
]
BASE_HASH = "18e27c9232db645772079e726964b631210e5bd3610a98630b30ad93bad5326b"


def measure(plan, acts):
    assert len(acts) == len(plan) == 4
    result = {}
    for n, (act, questions) in enumerate(zip(plan, acts), 1):
        elapsed = index = 0
        for segment in act["segments"]:
            for r in range(segment["rounds"]):
                q = questions[index]
                index += 1
                assert q["kind"].lower() == segment["id"]
                intro = segment.get("welcomeSeconds", 0) if not r else 0
                assert intro == (5 if (n, index) == (1, 1) else 0)
                memory = 5 if q["kind"] == "Five" else 0
                answer = segment["answerSeconds"] - memory
                reveal = segment["revealSeconds"] - intro
                elapsed += intro + memory + answer + reveal
                fields = {
                    "prompt": (" ".join([q["prompt"], *q.get("options", [])]), answer),
                    "explanation": (q["explanation"], reveal),
                }
                if memory:
                    fields["memory"] = (q["memory"], memory)
                for key, (text, duration) in fields.items():
                    assert duration > 0 and text.strip() and q[key].strip()
                    result[n, index, key] = len(text), duration
        assert elapsed == 900 and index == len(questions)
    assert len(result) == 76 * 2 + 10
    return result


def controls(plan, acts):
    ref = measure(plan, acts)
    assert ref[1, 1, "explanation"][1] == 7
    assert ref[1, 1, "prompt"][1] == 13
    assert ref[1, 2, "explanation"][1] == 12
    assert ref[1, 3, "memory"] == (46, 5)
    assert ref[4, 19, "prompt"][1] == 40
    for field, value in [("answerSeconds", 19), ("id", "duel"), ("welcomeSeconds", 6)]:
        invalid = deepcopy(plan)
        invalid[0]["segments"][0][field] = value
        try:
            measure(invalid, acts)
        except AssertionError:
            continue
        raise AssertionError(field)


def main():
    if not __debug__:
        raise RuntimeError("Kör utan -O för att behålla kontrollerna.")
    plan = json.loads((ROOT / "shows/kvall.json").read_text(encoding="utf-8"))
    folder = ROOT / "src/Studio77.Server/Episodes"
    current = [json.loads((folder / f"{name}-act.json").read_text(encoding="utf-8"))
               for name in ("first", "second", "third", "fourth")]
    base = deepcopy(current)
    for act, index, key, old in ORIGINAL:
        base[act - 1][index - 1][key] = old
    assert hashlib.sha256(json.dumps(base, sort_keys=True).encode()).hexdigest() == BASE_HASH
    controls(plan, base)
    before, after = measure(plan, base), measure(plan, current)
    assert {k for k in before if before[k] != after[k]} == {row[:3] for row in ORIGINAL}
    for act, index, key, _ in ORIGINAL:
        old, seconds = before[act, index, key]
        new, duration = after[act, index, key]
        assert seconds == duration and old - new >= 10
        print(f"{act}.{index} {seconds}s {old} → {new} ({new-old}) "
              f"{old/seconds:.2f} → {new/seconds:.2f} tecken/s")
    for data in (before, after):
        for key in ("memory", "prompt", "explanation"):
            rates = [n/t for (_, _, k), (n, t) in data.items() if k == key]
            print(key, len(rates), round(max(rates), 2), sum(x > 6 for x in rates))
        print("Totalt", sum(n for n, _ in data.values()))


if __name__ == "__main__":
    main()
