"""Kestrel pilot. Use Show__Smoke=false Show__QuestionSeconds=3 Show__RevealSeconds=1."""

import sys
from contextlib import ExitStack
from time import monotonic

from live import Client, check_privacy

# Independent fixture. Alternate the lead so the final changes the outcome.
CITIES = ("Paris", "London", "Stockholm", "Pisa", "New York")
PICTURES = (2, 0, 3, 1, 2)
CLOSEST = (365, 31, 77, 144, 60, 24)
FINAL = 1977
ANSWERS = PICTURES + CLOSEST + (FINAL,)


def scene(client, previous, expected):
    until = monotonic() + 10
    while monotonic() < until:
        if not client.states:
            client.read_message()
            continue
        state = client.states.pop(0)
        check_privacy(state, client.me)
        pair = (state["number"], state["phase"])
        assert pair in (previous, expected), (pair, previous, expected)
        if state["phase"] != "reveal":
            assert state.get("explanation") is None
            assert state.get("nextKind") is None
        if state["phase"] == "picture" and client.me:
            assert state.get("image") is None
        if pair == expected:
            return state
    raise TimeoutError(expected)


def verify(states, scores):
    fields = ("questionId", "deadline", "kind", "prompt", "options",
              "correctAnswer", "explanation", "winners")
    for state in states:
        assert all(state.get(key) == states[0].get(key) for key in fields)
        assert state["count"] == len(ANSWERS)
        assert {p["id"]: p["score"] for p in state["players"]} == scores


def pilot(stack, url):
    host, left, right = clients = [Client(stack, url) for _ in range(3)]
    code = host.call("Create")["code"]
    left.me = left.call("Join", code, "Ada", "A")["state"]["me"]
    right.me = right.call("Join", code, "Bo", "B")["state"]["me"]
    scores = {left.me: 0, right.me: 0}
    assert len(scores) == 2 and None not in scores
    seen = set()
    previous = (0, "lobby")
    host.call("Advance")

    for number, answer in enumerate(ANSWERS, 1):
        kind = "picture" if number <= len(PICTURES) else "closest"
        if number == len(ANSWERS):
            kind = "final"
        active = (number, kind)
        states = [scene(c, previous, active) for c in clients]
        verify(states, scores)
        assert all(p.get("award") is None for state in states for p in state["players"])
        task = states[0]
        question = task["questionId"]
        assert question and question not in seen and task["kind"] == kind
        assert task["deadline"] and task["prompt"].strip()
        assert all(s.get("receipt") is None for s in states)
        seen.add(question)
        if kind == "picture":
            assert task["image"] and len(set(task["options"])) == 4
            assert task["options"][answer] == CITIES[number - 1]
            filename = "".join(c for c in task["image"].lower() if c.isalpha())
            assert CITIES[number - 1].lower().replace(" ", "") not in filename, task["image"]
            wrong = (answer + 1) % 4
        else:
            assert not task["options"]
            wrong = answer + 4

        winner, loser = (left, right) if number % 2 else (right, left)
        receipt = winner.call("Submit", question, answer)
        assert receipt["answer"] == answer and receipt["playerId"] == winner.me
        for other in (host, loser):
            state = other.call("Read")
            check_privacy(state, other.me)
            assert state.get("receipt") is None and state.get("explanation") is None
            if other.me:
                assert state.get("image") is None
        assert loser.call("Submit", question, wrong)["answer"] == wrong
        scores[winner.me] += 200 if kind == "final" else 100

        previous = (number, "reveal")
        reveals = [scene(c, active, previous) for c in clients]
        verify(reveals, scores)
        assert reveals[0]["questionId"] == question and reveals[0]["correctAnswer"] == answer
        assert reveals[0]["explanation"].strip()
        following = (["picture"] * 5 + ["closest"] * 6 + ["final", None])[number]
        for state in reveals:
            assert state.get("nextKind") == following
            assert {p["id"]: p["award"] for p in state["players"]} == {
                winner.me: 200 if kind == "final" else 100, loser.me: 0
            }
        print(number, kind, scores[left.me], scores[right.me], flush=True)

    assert scores == {left.me: 600, right.me: 700}
    for client in clients:
        result = scene(client, previous, (len(ANSWERS), "result"))
        assert all(p.get("award") is None for p in result["players"])
        assert result["winners"] == [right.me]
        winner = next(p for p in result["players"] if p["id"] == right.me)
        assert (winner["name"], winner["avatar"], winner["score"]) == ("Bo", "B", 700)
    print("All 12 questions and reveals in sync. Bo wins 700 to 600.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    with ExitStack() as stack:
        pilot(stack, sys.argv[1] if len(sys.argv) > 1 else "ws://127.0.0.1:5187/show")
