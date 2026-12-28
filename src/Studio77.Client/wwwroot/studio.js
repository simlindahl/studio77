window.studio = (() => {
    let muted = false;
    const reactions = new Map([
        ["jubel", "Båda rätt! Dubbel konfetti."],
        ["lika", "Lika nära. Jag har mätt."],
        ["vandning", "Ny ledare! Håll i hatten."]
    ]);

    function mute(value) {
        muted = value;
        document.querySelectorAll("#monitor video:not([data-reaction]), #prize").forEach(media => media.muted = value);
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

    function direct(phase, number, silent, reaction) {
        muted = silent;
        const monitor = document.getElementById("monitor");
        const prize = document.getElementById("prize");
        if (!monitor || !prize) return;
        if (phase === "picture" && number === 1) return;

        monitor.querySelector("video")?.pause();
        monitor.replaceChildren();

        function cutaway(file, caption) {
            if (!monitor.isConnected || !monitor.offsetWidth) return;
            const video = clip(monitor, file, "cutaway");
            if (caption) {
                video.muted = true;
                video.dataset.reaction = reaction;
                const line = document.createElement("span");
                line.className = "reaction";
                line.textContent = caption;
                line.setAttribute("role", "status");
                monitor.append(line);
                video.onended = video.onerror = () => {
                    video.remove();
                    line.remove();
                };
            }
            video.play().catch(video.onerror);
        }

        if (phase === "lobby") {
            clip(monitor, "rune.webm", "greeting");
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
