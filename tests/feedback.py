"""Opt-in Chromium probe for all_rounds. No production telemetry."""
from math import ceil
from receipt import GATE

PROBE = """
window.samples = {frames: [], answers: [], waiting: 0};
let prev;
function frame(now) {
    if (prev && now > prev) samples.frames.push(now - prev);
    prev = now;
    requestAnimationFrame(frame);
}
document.addEventListener('click', event => {
    if (!event.target.closest('.choices button, .guess button[type=submit]')) return;
    if (window.releaseReplies) {
        window.holdReplies = true;
        setTimeout(window.releaseReplies, 120);
    }
    const start = event.timeStamp;
    function observe() {
        const status = document.querySelector('.pending, .locked');
        if (status) {
            samples.answers.push(performance.now() - start);
            if (status.matches('.pending') && window.holdReplies) samples.waiting++;
        }
        else if (performance.now() - start < 2000) requestAnimationFrame(observe);
    }
    requestAnimationFrame(observe);
}, true);
window.beginFrames = () => requestAnimationFrame(frame);
"""


def install(page, delayed):
    page.add_init_script((GATE if delayed else "") + PROBE)


def summarize(pages, delayed):
    for name, page in zip(("TV", "A", "B"), pages, strict=True):
        data = page.evaluate("window.samples")
        assert len(data["answers"]) == (0 if name == "TV" else 76)
        if delayed and name != "TV":
            print(name, "pending before release", data["waiting"])
            assert data["waiting"] == 76
        for key, target in (("frames", 1000 / 30), ("answers", 50)):
            values = sorted(data[key])
            if not values:
                continue
            stats = [round(values[ceil(len(values)*p)-1], 2) for p in (.5, .95, 1)]
            print(name, key, len(values), "ms p50/p95/max", stats,
                  "over", round(target, 2), sum(v > target for v in values))
