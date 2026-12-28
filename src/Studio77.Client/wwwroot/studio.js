window.studio = (() => {
    let muted = false;
    let sound;
    let loading;
    let started = false;
    let currentAct = 0;
    let introId = null;
    let welcoming = false;
    const subtitles = new Map([
        ["rune.webm", { opening: "God afton!", punchline: "Rune här. I färg.", at: 1.82 }],
        ["bulle.webm", { opening: "Bulle?", punchline: "Vilken bulle?", at: 2.17 }],
        ["klipp.webm", { opening: "Ja …", punchline: "det här klipper vi bort.", at: 1.25 }],
        ["tack.webm", { opening: "Tack för ikväll.", punchline: "Och god natt.", at: 2.42 }]
    ]);
    const reactions = new Map([
        ["jubel", { opening: "Båda rätt!", punchline: "Dubbel konfetti.", at: 1.80 }],
        ["lika", { opening: "Lika nära.", punchline: "Jag har mätt.", at: 2.11 }],
        ["vandning", { opening: "Ny ledare!", punchline: "Jag blinkade ju bara.", at: 1.91 }]
    ]);

    function mute(value) {
        muted = value;
        sound?.mute(value);
        if (currentAct === 2) window.studioIntro.mute(value);
        if (!value) sound?.unlock();
        document.querySelectorAll("#monitor video, #prize").forEach(media => media.muted = value);
    }

    function attachCaption(video, text, className) {
        const line = document.createElement("span");
        line.className = className;
        line.setAttribute("role", "status");
        line.textContent = text.opening;

        function syncLine() {
            if (!video.isConnected) return;
            if (video.currentTime >= text.at) line.textContent = text.punchline;
            else requestAnimationFrame(syncLine);
        }

        // A preloaded lobby preview must not speak or show its first line yet.
        video.addEventListener("playing", () => {
            if (!video.isConnected) return;
            video.after(line);
            syncLine();
        }, { once: true });
        video.onended = video.onerror = () => {
            video.remove();
            line.remove();
        };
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
        if (subtitles.has(file)) attachCaption(video, subtitles.get(file), "subtitle");
        return video;
    }

    // Use the host's actual start click to unlock playback.
    document.addEventListener("click", event => {
        if (introId !== null && event.target.closest("#replay")) {
            window.studioIntro.play(introId, muted);
            return;
        }
        const nextAct = event.target.closest("#next-act:enabled");
        if (nextAct) {
            sound?.unlock();
            if (nextAct.dataset.act === "2") window.studioIntro.unlock();
            return;
        }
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
        if (currentAct === 2) {
            window.studioIntro.unlock();
            return;
        }
        if (currentAct >= 3) return;
        const greeting = monitor.querySelector("video") || clip(monitor, "rune.webm", "greeting");
        greeting.currentTime = 0;
        greeting.play().catch(() => greeting.remove());
    }, true);

    function direct(phase, number, silent, reaction, deadline, questionSeconds, actNumber = 0, questionId = null) {
        muted = silent;
        currentAct = actNumber;
        if (introId !== null) window.studioIntro.stop();
        introId = phase === "intro" ? questionId : null;
        if (introId !== null) window.studioIntro.play(introId, muted);
        const monitor = document.getElementById("monitor");
        const prize = document.getElementById("prize");
        if (!monitor || !prize) return;
        if (phase === "welcome") {
            if (!monitor.querySelector("video")) {
                // A reloaded TV rejoins the current line without replaying the opening.
                const video = clip(monitor, "rune.webm", "greeting");
                video.onloadedmetadata = () => {
                    if (!video.isConnected) return;
                    const remaining = (Date.parse(deadline) - Date.now()) / 1000;
                    if (remaining <= 0) return video.remove();
                    video.currentTime = Math.max(0, video.duration - remaining);
                    video.play().catch(() => {
                        video.muted = true;
                        video.play().catch(() => video.remove());
                    });
                };
            }
        } else if (welcoming || phase !== "picture" || number !== 1) {
            monitor.querySelector("video")?.pause();
            monitor.replaceChildren();
        }

        welcoming = phase === "welcome";

        if (phase === "lobby" || deadline) {
            loading ??= import("./sound.js").then(module => {
                sound = module;
                if (started) sound.unlock();
                return sound.ready;
            }).catch(() => {});
        }
        const aside = reaction === "bulle" || reaction === "klipp";
        const hasClip = !!monitor.offsetWidth &&
            ((!actNumber && (number === 5 || number === 9)) || aside || reactions.has(reaction));
        sound?.direct(phase, number, deadline, questionSeconds, hasClip, silent);

        function cutaway(file, caption) {
            if (!monitor.isConnected || !monitor.offsetWidth) return;
            const video = clip(monitor, file, "cutaway");
            if (caption) {
                video.dataset.reaction = reaction;
                attachCaption(video, caption, "reaction");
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
            if (currentAct < 2) clip(monitor, "rune.webm", "greeting");
            return loading;
        } else if (phase === "reveal") {
            if (!actNumber && number === 5) cutaway("bulle.webm");
            else if (!actNumber && number === 9) cutaway("klipp.webm");
            else if (aside) cutaway(reaction + ".webm");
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
