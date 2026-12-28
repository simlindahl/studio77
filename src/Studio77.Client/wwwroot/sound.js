// Loaded only by the TV. A missing effect never delays a scene.
const context = new AudioContext();
const buffers = new Map();
const timers = [];
let source;
let silent = false;
let scene;

async function load(name) {
    const response = await fetch(name + ".mp3");
    if (!response.ok) return;
    const bytes = await response.arrayBuffer();
    buffers.set(name, await context.decodeAudioData(bytes));
}

export const ready = Promise.allSettled(["tick", "facit", "final"].map(load));

export function unlock() {
    if (context.state !== "running") context.resume().catch(() => {});
}

function stop() {
    source?.stop();
    source = null;
}

export function mute(value) {
    silent = value;
    if (silent) stop();
}

function play(name) {
    const buffer = buffers.get(name);
    if (!buffer || silent || source || document.hidden || context.state !== "running") return;
    const monitor = document.getElementById("monitor");
    if (!monitor || monitor.querySelector("video")) return;
    const node = context.createBufferSource();
    node.buffer = buffer;
    node.connect(context.destination);
    node.onended = () => {
        node.disconnect();
        if (source === node) source = null;
    };
    source = node;
    node.start();
}

export function direct(phase, number, deadline, questionSeconds, hasClip, muted) {
    mute(muted);
    const key = [phase, number, deadline].join("/");
    if (scene === key) return;
    scene = key;
    while (timers.length) clearTimeout(timers.pop());
    stop();

    const end = Date.parse(deadline);
    const now = Date.now();
    if (phase === "reveal" && !hasClip && end > now) play("facit");
    if (!["five", "risk", "duel", "last", "bluff", "majority", "room", "timeline", "connection", "picture", "closest", "final"].includes(phase) || !Number.isFinite(end)) return;

    const remaining = end - now;
    if (phase === "final" && remaining >= 13000 && remaining >= questionSeconds * 1000 - 500)
        play("final");

    for (const seconds of [3, 2, 1]) {
        const due = end - seconds * 1000;
        if (due < now - 150) continue;
        timers.push(setTimeout(() => {
            if (scene === key && Math.abs(Date.now() - due) <= 150) play("tick");
        }, Math.max(0, due - now)));
    }
}

document.addEventListener("visibilitychange", () => {
    if (document.hidden) stop();
});
context.addEventListener("statechange", () => {
    if (context.state !== "running") stop();
});
