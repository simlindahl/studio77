window.studio = (() => {
    let muted = false;
    let sound;
    let loading;
    let started = false;
    const reactions = new Map([
        ["jubel", { opening: "Båda rätt!", punchline: "Dubbel konfetti.", at: 1.80 }],
        ["lika", { opening: "Lika nära.", punchline: "Jag har mätt.", at: 2.11 }],
        ["vandning", { opening: "Ny ledare!", punchline: "Jag blinkade ju bara.", at: 1.91 }]
    ]);

    function mute(value) {
        muted = value;
        sound?.mute(value);
        if (!value) sound?.unlock();
        document.querySelectorAll("#monitor video, #prize").forEach(media => media.muted = value);
    }

    function clip(monitor, file, kind) {
        const video = document.createElement("video");
        video.className = kind;
        video.src = file;
        video.preload = "auto";
        video.playsInline = true;
        video.muted = muted;
        video.setAttribute("aria-label", kind === "greeting" ? "Rune hälsar välkommen" : "Rune kommenterar");
        video.onended = video.onerror = () => video.remove();
        monitor.replaceChildren(video);
        return video;
    }

    // Use the host's actual start click to unlock playback.
    document.addEventListener("click", event => {
        if (!event.target.closest("#start:enabled")) return;
        started = true;
        sound?.unlock();
        const prize = document.getElementById("prize");
        prize.muted = true;
        prize.play().then(() => {
            if (!prize.dataset.played) {
                prize.pause();
                prize.currentTime = 0;
            }
        }).catch(() => {});

        const monitor = document.getElementById("monitor");
        const greeting = monitor.querySelector("video") || clip(monitor, "rune.webm", "greeting");
        greeting.currentTime = 0;
        greeting.play().catch(() => greeting.remove());
    }, true);

    function direct(phase, number, silent, reaction, deadline, questionSeconds) {
        muted = silent;
        const monitor = document.getElementById("monitor");
        const prize = document.getElementById("prize");
        if (!monitor || !prize) return;
        if (phase !== "picture" || number !== 1) {
            monitor.querySelector("video")?.pause();
            monitor.replaceChildren();
        }

        if (phase === "lobby" || deadline) {
            loading ??= import("./sound.js").then(module => {
                sound = module;
                if (started) sound.unlock();
                return sound.ready;
            }).catch(() => {});
        }
        const hasClip = number === 5 || number === 9 || reactions.has(reaction);
        sound?.direct(phase, number, deadline, questionSeconds, hasClip, silent);

        function cutaway(file, caption) {
            if (!monitor.isConnected || !monitor.offsetWidth) return;
            const video = clip(monitor, file, "cutaway");
            if (caption) {
                video.dataset.reaction = reaction;
                const line = document.createElement("span");
                line.className = "reaction";
                line.textContent = caption.opening;
                line.setAttribute("role", "status");
                monitor.append(line);

                function syncLine() {
                    if (!video.isConnected) return;
                    if (video.currentTime >= caption.at) line.textContent = caption.punchline;
                    else requestAnimationFrame(syncLine);
                }
                video.addEventListener("playing", syncLine, { once: true });
                video.onended = video.onerror = () => {
                    video.remove();
                    line.remove();
                };
            }
            video.play().catch(error => {
                if (caption && video.isConnected && !video.muted && error.name === "NotAllowedError") {
                    video.muted = true;
                    video.play().catch(video.onerror);
                } else {
                    video.onerror();
                }
            });
        }

        if (phase === "lobby") {
            clip(monitor, "rune.webm", "greeting");
            return loading;
        } else if (phase === "reveal") {
            if (number === 5) cutaway("bulle.webm");
            else if (number === 9) cutaway("klipp.webm");
            else if (reactions.has(reaction)) cutaway(reaction + ".webm", reactions.get(reaction));
        } else if (phase === "result") {
            prize.dataset.played = "true";
            prize.muted = muted;
            prize.currentTime = 0;
            prize.onended = () => cutaway("tack.webm");
            prize.play().catch(() => {});
        }
    }

    return { direct, mute };
})();
