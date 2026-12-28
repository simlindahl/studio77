"""Fresh local cloud-mode server on 5187. Production clock, first question of four full shows."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from threading import Barrier
from time import monotonic, sleep

from live import Client, Rejected

URL = "ws://127.0.0.1:5187/show"
SIZES = (2, 4, 8, 16)


def create_rooms(stack, pool):
    hosts = [Client(stack, URL) for _ in range(8)]
    gate = Barrier(len(hosts))

    def create(host):
        gate.wait(timeout=5)
        try:
            session = host.call("CreateShow")
        except Rejected as error:
            assert "Alla fyra spelrum är upptagna" in str(error), "Unexpected rejection"
            return None
        assert session["state"]["fullShow"]
        return host, session["code"]

    rooms = [room for room in pool.map(create, hosts) if room]
    assert len(rooms) == len(SIZES), f"{len(rooms)} of eight rooms admitted, expected four"
    assert len({code for host, code in rooms}) == len(rooms)
    print("Eight simultaneous CreateShow requests, four admitted and four rejected")
    return rooms


def wait_for(host, condition, timeout):
    deadline = monotonic() + timeout
    while monotonic() < deadline:
        state = host.call("Read")
        if condition(state):
            return state
        sleep(.2)
    raise AssertionError(f"Timed out in {state['phase']}")


def play(room, size, ready):
    host, code = room
    with ExitStack() as stack:
        phones = [Client(stack, URL) for _ in range(size)]
        for index, phone in enumerate(phones):
            session = phone.call("Join", code, f"Lag {index}", "★")
            phone.me = session["state"]["me"]
            if index == 0:
                key = session["key"]
        ready.wait(timeout=15)
        assert host.call("Advance")["phase"] == "welcome"
        state = wait_for(host, lambda s: s["phase"] == "five" and s["options"], 16)
        assert state["options"][2] == "Röd"
        question = state["questionId"]

        # Every room has the same player names but different totals and unique identities.
        scores, receipts = {}, {}
        start = monotonic()
        for index, phone in enumerate(phones):
            answer = 2 if index < size // 2 else 1
            receipt = phone.call("Submit", question, answer)
            assert receipt["playerId"] == phone.me and receipt["questionId"] == question
            assert receipt["answer"] == answer
            receipts[phone.me] = receipt
            scores[phone.me] = 100 if answer == 2 else 0
        submit_time = monotonic() - start
        assert len(scores) == size and host.call("Read")["receipt"] is None

        first = phones[0]
        first.socket.close()
        wait_for(host, lambda s: any(p["id"] == first.me and not p["connected"] for p in s["players"]), 3)
        start = monotonic()
        resumed = Client(stack, URL)
        resumed.me = first.me
        restored = resumed.call("Resume", code, key)["state"]
        resume_time = monotonic() - start
        assert resume_time < 5 and restored["me"] == first.me and restored["receipt"] == receipts[first.me]
        assert resumed.call("Submit", question, 2) == receipts[first.me]
        phones[0] = resumed

        wait_for(host, lambda s: s["phase"] == "reveal", 16)
        for client in (host, *phones):
            result = client.wait("reveal")
            assert result["code"] == code and result["questionId"] == question
            assert result["correctAnswer"] == 2 and result["receipt"] == receipts.get(client.me)
            assert {p["id"]: p["score"] for p in result["players"]} == scores
        return question, set(scores), submit_time, resume_time


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    with ExitStack() as stack, ThreadPoolExecutor(max_workers=8) as pool:
        rooms = create_rooms(stack, pool)
        ready = Barrier(len(rooms))
        tasks = [pool.submit(play, room, size, ready) for room, size in zip(rooms, SIZES, strict=True)]
        questions, players = set(), set()
        for task in tasks:
            question, ids, submit_time, resume_time = task.result()
            assert question not in questions and players.isdisjoint(ids)
            questions.add(question)
            players.update(ids)
            print(f"{len(ids)} players, all submissions {submit_time:.3f}s, resume {resume_time:.3f}s")
        print(f"OK: {len(questions)} simultaneous openings, {len(players)} isolated receipts and scores")
