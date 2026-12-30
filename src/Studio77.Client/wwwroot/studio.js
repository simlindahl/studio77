window.studio = (() => {
    let muted = false;
    let sound;
    let loading;
    let started = false;
    let currentAct = 0;
    let introId = null;
    let welcoming = false;
    const subtitles = new Map([
        ["nyar-2026/start.webm", { opening: "Gott slut!", punchline: "Rune här, direkt från framtiden!", at: 1.52 }],
        ["nyar-2026/slut.webm", { opening: "Gott nytt år!", punchline: "Nu kör vi!", at: 1.97 }],
        ["rune.webm", { opening: "God afton!", punchline: "Rune här. I färg.", at: 1.82 }],
        ["bulle.webm", { opening: "Bulle?", punchline: "Vilken bulle?", at: 2.17 }],
        ["klipp.webm", { opening: "Ja …", punchline: "det här klipper vi bort.", at: 1.25 }],
        ["tack.webm", { opening: "Tack för ikväll.", punchline: "Och god natt.", at: 2.42 }]
    ]);
    const reactions = new Map([
        ["retur", { opening: "Du igen?", punchline: "Välkommen tillbaka!", at: 1.83 }],
        ["jubel", { opening: "Båda rätt!", punchline: "Dubbel konfetti.", at: 1.80 }],
        ["lika", { opening: "Lika nära.", punchline: "Jag har mätt.", at: 2.11 }],
        ["vandning", { opening: "Ny ledare!", punchline: "Jag blinkade ju bara.", at: 1.91 }]
    ]);

    // Unlock on the TV's create gesture. Joining from a phone never loads the band.
    let band;
    function unlockBand() {
        if (!window.AudioContext) return;
        try {
            band ??= createBand(new AudioContext());
            band.resume();
        } catch { /* Optional score. Never block room creation or Rune's own player. */ }
    }

    function createBand(context) {
        const master = context.createGain();
        master.connect(context.destination);
        const clips = new Map();
        const voices = new Map();
        let phase, observer, players = 0, entrance = false, entering = false;
        const now = () => context.currentTime;

        function stop(name, fade = .12) {
            const voice = voices.get(name);
            if (!voice) return;
            voices.delete(name);
            const { gain, node } = voice;
            gain.cancelScheduledValues(now());
            gain.setTargetAtTime(0, now(), fade / 5);
            node.stop(now() + fade);
        }

        function play(name, volume, loop = false) {
            if (document.hidden || muted || !clips.has(name) || context.state !== "running") return;
            stop(name);
            const node = context.createBufferSource();
            const strip = context.createGain();
            const gain = strip.gain;
            const filter = context.createBiquadFilter();
            filter.type = "lowpass";
            filter.frequency.value = 18000;
            filter.Q.value = -3;
            node.buffer = clips.get(name);
            node.loop = loop;
            node.connect(filter).connect(strip).connect(master);
            const voice = { node, gain, filter };
            voices.set(name, voice);
            gain.value = volume;
            node.onended = () => {
                if (voices.get(name) === voice) voices.delete(name);
                node.disconnect();
                filter.disconnect();
                strip.disconnect();
            };
            node.start();
            return voice;
        }

        // Open up the high end as people join. Keep one continuous musical clock.
        function mix() {
            if (phase !== "interval" && (phase !== "lobby" || entering)) return;
            const bed = voices.get("orkester") || play("orkester", 0, true);
            if (!bed) return;
            const stage = phase === "interval" ? 1 : Math.min(players, 2);
            bed.filter.frequency.setTargetAtTime([1800, 4800, 16000][stage], now(), .26);
            bed.gain.setTargetAtTime(voices.has("vinjett") ? .035 : [.24, .30, .38][stage], now(), .20);
        }

        function attendance() {
            const count = parseInt(document.getElementById("attendance")?.textContent, 10) || 0;
            document.documentElement.dataset.studioPlayers = count;
            if (players < 2 && count >= 2 && !entering) play("publik", .19);
            players = count;
            mix();
        }

        function live() {
            master.gain.value = muted || document.hidden ? 0 : 1;
            if (!master.gain.value) {
                for (const name of voices.keys()) stop(name);
                entrance = false;
                return;
            }
            if (context.state !== "running") return;
            if (phase === "lobby" && entrance && clips.has("vinjett")) {
                entrance = false;
                const fanfare = play("vinjett", .44);
                if (fanfare) fanfare.node.addEventListener("ended", mix);
            }
            mix();
        }

        // No awaited downloads in the room or question paths.
        for (const name of ["vinjett", "orkester", "publik"]) {
            fetch(name + ".mp3").then(async response => {
                if (!response.ok) return;
                clips.set(name, await context.decodeAudioData(await response.arrayBuffer()));
                live();
            }).catch(() => {});
        }

        document.addEventListener("visibilitychange", live);
        context.addEventListener("statechange", live);
        return {
            live,
            resume() {
                if (context.state !== "running") context.resume().catch(() => {});
            },
            start() {
                entering = true;
                entrance = false;
                for (const name of voices.keys()) stop(name, .06);
            },
            scene(next) {
                observer?.disconnect();
                if (phase !== next) {
                    for (const name of voices.keys()) stop(name, next === "intro" ? .02 : .14);
                    phase = next;
                }
                entering = false;
                if (phase === "lobby") {
                    const status = document.getElementById("attendance");
                    if (!status) return;
                    entrance = true;
                    // Player updates don't change Blazor's scene key.
                    observer = new MutationObserver(attendance);
                    observer.observe(status, { subtree: true, childList: true, characterData: true });
                    attendance();
                } else if (phase === "welcome") {
                    // Rune's voice is mixed much lower than the music masters.
                    play("vinjett", .045);
                }
                live();
            },
            afterLine(file) {
                if (file === "rune.webm" && phase === "welcome")
                    voices.get("vinjett")?.gain.setTargetAtTime(.38, now(), .09);
                if (file === "tack.webm" && phase === "result") play("publik", .28);
            }
        };
    }

    function mute(value) {
        muted = value;
        sound?.mute(value);
        if (!value) band?.resume();
        band?.live();
        if (currentAct === 2) window.studioIntro.mute(value);
        if (!value) sound?.unlock();
        document.querySelectorAll("#monitor video, #prize").forEach(media => media.muted = value);
    }

    // A single burst in the wings. Leave the names and captions clear.
    function confetti(stage) {
        const main = stage.closest("main");
        if (!main?.querySelector(".winner")) return;
        const wings = document.createElement("div");
        wings.setAttribute("aria-hidden", "true");
        wings.style.cssText = "position:absolute;inset:0;pointer-events:none;overflow:hidden;border-radius:inherit";
        main.append(wings);
        const colors = ["#ffbc62", "#fff1bd", "#ec7755", "#75ccc2"];
        const falls = Array.from({length: 32}, (_, i) => {
            const paper = document.createElement("i");
            const side = i % 2 ? "right" : "left";
            paper.style.cssText = `position:absolute;top:-2%;${side}:${1 + (i*7%11)}%;width:.25rem;height:.53rem;background:${colors[i%4]}`;
            wings.append(paper);
            return paper.animate([
                { transform: "translate(0,0)" },
                { transform: "translate(2vw,33svh) rotateX(300deg) rotate(140deg)", offset: .46 },
                { transform: "translate(-1vw,105svh) rotateX(760deg) rotate(370deg)" }
            ], {duration: 1600 + i%5*170, delay: i*26, easing: "ease-in"}).finished;
        });
        Promise.allSettled(falls).then(() => wings.remove());
    }

    // The muted wide shot stays behind speech. No timers drive the game clock.
    function floorDirector(stage) {
        const idle = stage.querySelector("video");
        idle.muted = true;
        const motion = matchMedia("(prefers-reduced-motion: reduce)");
        let insert, timer, visible, light;
        const lifecycle = new AbortController();
        const signal = lifecycle.signal;

        function reset(keepGesture = false) {
            clearTimeout(timer);
            light?.cancel();
            if (!keepGesture) clearGesture();
        }

        function clearGesture() {
            if (!insert) return;
            insert.pause();
            insert.remove();
            insert = null;
        }

        function resume() {
            visible = !!stage.offsetWidth && !document.hidden && !motion.matches;
            if (!stage.isConnected) {
                resize.disconnect();
                lifecycle.abort();
            }
            if (!visible) {
                idle.pause();
                reset();
                return;
            }
            if (!idle.src) idle.src = "vila.webm";
            idle.play().catch(() => {});
        }

        function gesture(name) {
            if (!visible || !stage.isConnected) return;
            const take = document.createElement("video");
            insert = take;
            take.muted = take.playsInline = true;
            take.src = name + ".webm";
            take.onplaying = () => take.classList.add("live");
            take.ontimeupdate = () => {
                if (take.duration - take.currentTime < .32) take.classList.remove("live");
            };
            take.onended = take.onerror = () => { if (take === insert) clearGesture(); };
            stage.append(take);
            take.play().catch(take.onerror);
        }

        const resize = new ResizeObserver(resume);
        resize.observe(stage);
        motion.addEventListener("change", resume, {signal});
        document.addEventListener("visibilitychange", resume, {signal});
        resume();
        return (phase, number, speaking, rewarded, deadline) => {
            const followThrough = phase === "reveal" && insert?.dataset.card === "reading"
                && insert?.classList.contains("live") && insert.currentTime >= 1.5;
            reset(followThrough && !speaking);
            if (!visible || speaking || phase === "welcome") return;
            if (phase === "result") {
                gesture("nick");
                confetti(stage);
            } else if (phase === "interval" || phase === "lobby") gesture("blink");
            else if (phase === "reveal") {
                // Look at the answer instead of celebrating a miss.
                const response = rewarded === 0 ? "blick" : rewarded > 1 ? "blink" : "nick";
                if (!followThrough) gesture(response);
                else if (rewarded > 0) {
                    timer = setTimeout(() => {
                        clearGesture();
                        gesture(response);
                    }, 1500);
                }
                stage.closest("main")?.querySelector(".solution")?.animate([
                    { textShadow: "0 0 .45em #ffae5180" },
                    { textShadow: "0 0 .45em transparent" }
                ], 850);
            } else if (["risk", "duel", "last", "bluff", "majority", "room", "timeline", "connection", "closest", "final"].includes(phase)) {
                // Let Rune look up from his card as the answer appears. Skip late arrivals.
                const end = Date.parse(deadline);
                const lead = 2000;
                if (end - Date.now() >= lead) {
                    timer = setTimeout(() => {
                        if (!visible || !stage.isConnected || end - Date.now() < lead - 200) return;
                        gesture("blick");
                        insert.dataset.card = "reading";
                        light = stage.animate([
                            { filter: "brightness(1)" },
                            { filter: "brightness(.74)", offset: .62 },
                            { filter: "brightness(.74)" }
                        ], { duration: lead, fill: "forwards", easing: "ease-in-out" });
                    }, end - Date.now() - lead);
                }
            } else if (phase !== "intro" && phase !== "five" && number % 3 !== 0) {
                timer = setTimeout(() => gesture("blick"), 550);
            }
        };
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
        video.onended = video.onerror = event => {
            // Hold Rune through the final brass hit. The next scene clears the monitor.
            if (event?.type === "ended" && welcoming && video.classList.contains("greeting")) return;
            video.remove();
            line.remove();
        };
    }

    function clip(monitor, file, kind) {
        const video = document.createElement("video");
        video.className = kind;
        const holiday = monitor.closest('main[data-program="nyar-2026"]');
        const source = holiday && file === "rune.webm" ? "nyar-2026/start.webm"
            : holiday && file === "tack.webm" ? "nyar-2026/slut.webm" : file;
        video.src = source;
        video.preload = "auto";
        video.addEventListener("ended", () => band?.afterLine(file), { once: true });
        video.playsInline = true;
        video.muted = muted;
        video.setAttribute("aria-label", kind === "greeting" ? "Rune hälsar välkommen" : "Rune kommenterar");
        video.onended = video.onerror = () => video.remove();
        video.addEventListener("playing", () => video.classList.add("live"));
        video.addEventListener("timeupdate", () => {
            if (video.duration - video.currentTime < .34 && !welcoming)
                video.classList.remove("live");
        });
        monitor.replaceChildren(video);
        if (subtitles.has(source)) attachCaption(video, subtitles.get(source), "subtitle");
        return video;
    }

    // Use the host's actual start click to unlock playback.
    document.addEventListener("click", event => {
        if (event.target.closest("main .intro > button:enabled:not(.ghost)")) unlockBand();
        if (introId !== null && event.target.closest("#replay")) {
            window.studioIntro.play(introId, muted);
            return;
        }
        const nextAct = event.target.closest("#next-act:enabled");
        if (nextAct) {
            band?.start();
            sound?.unlock();
            if (nextAct.dataset.act === "2") window.studioIntro.unlock();
            return;
        }
        if (!event.target.closest("#start:enabled")) return;
        started = true;
        if (document.getElementById("attendance")) unlockBand();
        band?.start();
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

    function direct(phase, number, silent, reaction, deadline, questionSeconds, actNumber = 0, questionId = null, rewarded = 0) {
        muted = silent;
        currentAct = actNumber;
        document.documentElement.dataset.studioPhase = phase;
        band?.scene(phase);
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
        const stage = document.getElementById("continuity");
        if (stage) {
            stage.director ??= floorDirector(stage);
            stage.director(phase, number, phase === "reveal" && hasClip, rewarded, deadline);
        }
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

// A local broadcast insert. No game state, points or server deadlines are changed.
document.addEventListener("click", event => {
    const trigger = event.target.closest("#midnight");
    if (!trigger || document.getElementById("twelve")) return;
    const dialog = document.createElement("dialog");
    dialog.id = "twelve";
    dialog.setAttribute("aria-label", "Tolvslaget");
    dialog.innerHTML = `<small>STUDIO 77　✦　NYÅRSAFTON</small>
        <div class="face"><i></i><output aria-live="polite">2026</output></div>
        <p>Starta tio sekunder före tolv. Spelet fortsätter i bakgrunden.</p>
        <button class="go">Starta nedräkning</button><button class="ghost">Stäng</button>`;
    document.body.append(dialog);
    let timer;
    const tick = new Audio("tick.mp3"), cheer = new Audio("publik.mp3");
    const play = audio => {
        if (document.getElementById("sound")?.getAttribute("aria-pressed") !== "false") return;
        audio.currentTime = 0;
        audio.play().catch(() => {});
    };
    dialog.querySelector(".ghost").onclick = () => dialog.close();
    dialog.onclose = () => {
        clearTimeout(timer);
        tick.pause();
        cheer.pause();
        dialog.remove();
        trigger.focus();
    };
    dialog.querySelector(".go").onclick = function () {
        this.hidden = true;
        const end = performance.now() + 10000;
        const step = () => {
            const ms = end - performance.now();
            const left = Math.max(0, Math.ceil(ms / 1000));
            dialog.querySelector("output").value = left || "2027";
            dialog.style.setProperty("--angle", -left * 6 + "deg");
            dialog.querySelector("p").textContent = left ? "Räkna med Rune!" : "Gott nytt år!";
            if (left) {
                play(tick);
                timer = setTimeout(step, Math.max(10, ms - (left - 1) * 1000 + 1));
            } else {
                dialog.classList.add("celebrate");
                play(cheer);
            }
        };
        step();
    };
    dialog.showModal();
});
