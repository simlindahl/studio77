// Reuse one TV audio element so a replay can never overlap a previous take.
window.studioIntro = (() => {
    let player;
    function audio() {
        return player ??= new Audio();
    }
    function stop() {
        if (!player) return;
        player.pause();
    }
    function mute(value) {
        if (player) player.muted = value;
    }
    function play(id, muted) {
        stop();
        const track = audio();
        if (track.dataset.take !== String(id)) {
            track.dataset.take = String(id);
            track.src = "intro/" + id;
        } else {
            // Seeking may issue a range request. Only replay while this question is live.
            track.currentTime = 0;
        }
        track.muted = muted;
        track.play().catch(() => {
            // The replay button provides a fresh user gesture after a TV reload.
        });
    }
    function unlock() {
        const track = audio();
        track.src = "tick.mp3";
        track.muted = true;
        track.play().catch(() => {});
    }
    return { play, stop, mute, unlock };
})();
