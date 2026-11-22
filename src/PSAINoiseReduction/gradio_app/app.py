import gradio as gr

from api_app.processing import process_uploaded_photo, set_video_parameters
from api_app.state import stream_status
from .player import LiveVideoPlayer
from .presets import NOISE_TYPES, PRESETS, QUALITY_LEVELS

IMAGE_HEIGHT = 420


def parameters(prompt, noise_type, quality, strength):
    return dict(prompt=prompt.strip(), noise_type=noise_type, quality=quality, strength=strength)


def stream_info():
    status = stream_status()
    if status["last_error"]:
        return f"Ошибка приёма: {status['last_error']}"
    if not status["connected"]:
        return "Ожидание VideoClient…"
    return f"Принято кадров: {status['frames_received']} · Частота источника: {status['metadata']['fps']} FPS"


def build_panel():
    with gr.Blocks(title="Denoise Studio") as demo:
        gr.Markdown("# Denoise Studio")
        mode = gr.Radio(
            choices=[("Видеопоток", "video"), ("Фотография", "photo")],
            value="video",
            label="Режим работы",
        )

        with gr.Row(equal_height=True):
            with gr.Column(scale=1, min_width=280):
                photo_input = gr.Image(
                    label="Исходная фотография",
                    type="pil",
                    sources=["upload", "clipboard"],
                    height=IMAGE_HEIGHT,
                    buttons=["fullscreen"],
                    visible=False,
                )
                with gr.Group() as video_source:
                    gr.Markdown("### Исходный видеопоток")
                    LiveVideoPlayer(source=True)
            with gr.Column(scale=1, min_width=280):
                photo_output = gr.Image(
                    label="Результат шумоподавления",
                    type="pil",
                    format="png",
                    height=IMAGE_HEIGHT,
                    buttons=["download", "fullscreen"],
                    visible=False,
                )
                with gr.Group() as video_output:
                    gr.Markdown("### Обработанный видеопоток")
                    LiveVideoPlayer(source=False)

        photo_actions = gr.Row(visible=False)
        with photo_actions:
            photo_process = gr.Button("Обработать фотографию", variant="primary", size="lg")
        photo_status = gr.Markdown(visible=False)

        stream_status = gr.Markdown("Ожидание VideoClient…", visible=True)

        with gr.Accordion("Промпт и настройки шумоподавления", open=True):
            prompt = gr.Textbox(
                label="Промпт",
                lines=2,
                placeholder="Опишите желаемый результат шумоподавления",
            )
            with gr.Row(equal_height=True):
                preset = gr.Dropdown(
                    label="Пресет",
                    choices=list(PRESETS),
                    value="Стандарт",
                )
                noise_type = gr.Dropdown(
                    label="Тип шума",
                    choices=[(label, key) for key, label in NOISE_TYPES],
                    value="auto",
                )
                quality = gr.Radio(
                    label="Качество обработки",
                    choices=[(label, key) for key, label in QUALITY_LEVELS],
                    value="balanced",
                )
            strength = gr.Slider(
                label="Сила шумоподавления",
                minimum=0,
                maximum=1,
                step=0.05,
                value=0.5,
            )

        timer = gr.Timer(1)
        timer.tick(stream_info, outputs=stream_status, show_progress="hidden")
        inputs = [prompt, noise_type, quality, strength]
        def switch_mode(selected: str):
            is_photo = selected == "photo"
            return (
                gr.update(visible=is_photo),
                gr.update(visible=not is_photo),
                gr.update(visible=is_photo),
                gr.update(visible=not is_photo),
                gr.update(visible=is_photo),
                gr.update(visible=is_photo),
                gr.update(visible=not is_photo),
            )

        mode.change(
            switch_mode,
            inputs=mode,
            outputs=[photo_input, video_source, photo_output, video_output,
                     photo_actions, photo_status, stream_status],
            show_progress="hidden",
            api_name="switch_mode",
        )

        preset.change(lambda name: PRESETS[name], preset, [noise_type, quality, strength])
        def update_video_settings(selected_mode, *values):
            if selected_mode == "video":
                set_video_parameters(parameters(*values))

        gr.on([noise_type.change, quality.change, strength.change, prompt.change],
              update_video_settings, [mode, *inputs])

        def process_photo(image, *values):
            if image is None:
                return None, "Сначала загрузите фотографию."
            result = process_uploaded_photo(image, parameters(*values))
            return result, "Фотография обработана."

        photo_process.click(process_photo, [photo_input, *inputs],
                            [photo_output, photo_status])
    return demo


demo = build_panel()
