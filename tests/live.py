"""Run against local Kestrel with Show__QuestionSeconds=3 Show__RevealSeconds=1."""

import json
import sys
from contextlib import ExitStack
from itertools import count
from time import monotonic

from websockets.sync.client import connect


class Rejected(Exception):
    pass


class Client:
    def __init__(self, stack, url):
        self.socket = stack.enter_context(connect(url, open_timeout=5))
        self.ids = count(1)
        self.messages = self.receive()
        self.send({"protocol": "json", "version": 1})
        assert next(self.messages) == {}, "SignalR handshake failed"
        self.states = []
        self.me = None

    def send(self, message):
        self.socket.send(json.dumps(message) + "\x1e")

    def receive(self):
        while True:
            for frame in self.socket.recv(timeout=10).split("\x1e"):
                if frame:
                    yield json.loads(frame)

    def read_message(self):
        message = next(self.messages)
        if message["type"] == 1 and message["target"] == "State":
            self.states.append(message["arguments"][0])
        return message

    def call(self, method, *args):
        token = str(next(self.ids))
        self.send({"type": 1, "invocationId": token, "target": method, "arguments": args})
        until = monotonic() + 10
        while monotonic() < until:
            reply = self.read_message()
            if reply["type"] == 3 and reply["invocationId"] == token:
                if "error" in reply:
                    raise Rejected(reply["error"])
                return reply["result"]
        raise TimeoutError(method)

    def wait(self, phase, condition=lambda state: True):
        until = monotonic() + 10
        while monotonic() < until:
            if not self.states:
                self.read_message()
                continue
            state = self.states.pop(0)
            check_privacy(state, self.me)
            if state["phase"] == phase and condition(state):
                return state
        raise TimeoutError(phase)


def check_privacy(state, me):
    assert state["me"] == me, "Wrong recipient"
    receipt = state.get("receipt")
    if receipt:
        assert state["me"] and receipt["playerId"] == state["me"], "Foreign receipt"
    if state["phase"] in ("picture", "closest", "final"):
        assert state.get("correctAnswer") is None, "Premature disclosure"


def play(stack, url):
    host, left, right = [Client(stack, url) for _ in range(3)]
    code = host.call("Create")["code"]
    first = left.call("Join", code, "Ada", "1")
    second = right.call("Join", code, "Bo", "2")
    ada, bo = first["state"]["me"], second["state"]["me"]
    assert ada and bo and ada != bo
    left.me, right.me = ada, bo

    try:
        right.call("Advance")
    except Rejected:
        pass
    else:
        raise AssertionError("Player advanced lobby")
    assert host.call("Read")["phase"] == "lobby"

    picture = host.call("Advance")
    question = picture["questionId"]
    assert picture["phase"] == "picture"
    receipt = left.call("Submit", question, 2)
    assert receipt["playerId"] == ada
    for other in (right, host):
        assert other.call("Read").get("receipt") is None

    left.socket.close()
    host.wait("picture", lambda s: any(p["id"] == ada and not p["connected"] for p in s["players"]))
    start = monotonic()
    resumed = Client(stack, url)
    resumed.me = ada
    state = resumed.call("Resume", code, first["key"])["state"]
    elapsed = monotonic() - start
    assert elapsed < 5 and state["me"] == ada and state["receipt"] == receipt
    assert len(state["players"]) == 2
    player = next(p for p in state["players"] if p["id"] == ada)
    assert player["connected"] and player["name"] == "Ada" and player["avatar"] == "1"
    assert resumed.call("Submit", question, 2) == receipt
    assert right.call("Submit", question, 2)["playerId"] == bo
    print(f"Lobby, access control, receipt and resume OK ({elapsed:.3f}s locally)")

    assert host.wait("reveal")["correctAnswer"] == 2
    closest = right.wait("closest")
    assert closest.get("receipt") is None
    resumed.call("Submit", closest["questionId"], 103)
    right.call("Submit", closest["questionId"], 94)
    assert host.wait("reveal")["correctAnswer"] == 100
    final = resumed.wait("final")
    assert {p["id"]: p["score"] for p in final["players"]} == {ada: 200, bo: 100}
    resumed.socket.close()
    right.call("Submit", final["questionId"], 50)
    assert host.wait("reveal")["correctAnswer"] == 50

    for client in (host, right):
        result = client.wait("result")
        assert result["winners"] == [bo]
        assert {p["id"]: p["score"] for p in result["players"]} == {ada: 200, bo: 300}
    latest = Client(stack, url).call("Resume", code, first["key"])["state"]
    assert latest["phase"] == "result" and latest["me"] == ada and latest["winners"] == [bo]
    print("Three automatic rounds, disconnected finalist and final result OK (200 vs 300)")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    with ExitStack() as stack:
        play(stack, sys.argv[1] if len(sys.argv) > 1 else "ws://127.0.0.1:5187/show")
