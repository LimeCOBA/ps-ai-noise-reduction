const video = element.querySelector("video");
const message = element.querySelector("p");
message.textContent = "Ожидание VideoClient…";
const media = new MediaSource();
video.muted = true;
video.src = URL.createObjectURL(media);
media.addEventListener("sourceopen", async () => {
    const controller = new AbortController();
    element.querySelector('[data-action="play"]').addEventListener("click", () => video.play(), {signal:controller.signal});
    element.querySelector('[data-action="pause"]').addEventListener("click", () => video.pause(), {signal:controller.signal});
    window.addEventListener("pagehide", () => controller.abort(), {once:true});
    try {
        const buffer = media.addSourceBuffer('video/webm; codecs="vp8"');
        const response = await fetch(video.dataset.stream, {signal:controller.signal});
        if (!response.ok) throw Error(response.statusText);
        const reader = response.body.getReader();
        while (element.isConnected) {
            const {value, done} = await reader.read();
            if (done) break;
            const updated = () => new Promise(resolve => buffer.addEventListener("updateend", resolve, {once:true}));
            let ready = updated();
            buffer.appendBuffer(value);
            await ready;
            if (video.buffered.length) message.textContent = "";
            if (video.currentTime > 30 && buffer.buffered.length && buffer.buffered.start(0) < video.currentTime - 30) {
                ready = updated();
                buffer.remove(0, video.currentTime - 20);
                await ready;
            }
        }
    } catch (error) {
        message.textContent = "Ошибка воспроизведения: " + error.message;
    } finally {
        controller.abort();
        URL.revokeObjectURL(video.src);
    }
}, {once:true});
