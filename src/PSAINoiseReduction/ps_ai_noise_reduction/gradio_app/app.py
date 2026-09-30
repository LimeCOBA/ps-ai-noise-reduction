import gradio as gr

from core.processing import process


def run(source, prompt):
    return process(source, prompt)


def stop():
    return ""


css = """
#source,
#filtered {
    min-height: 400px;
}

#prompt {
    min-height: 100px;
}

#buttons {
    justify-content: center;
}

#buttons button {
    min-width: 120px;
}
"""


with gr.Blocks(
    title="Site",
    css=css,
) as app:

    with gr.Row():

        source = gr.Textbox(
            placeholder="ИСХОДНИК",
            show_label=False,
            lines=18,
            elem_id="source",
        )

        filtered = gr.Textbox(
            placeholder="ОТФИЛЬТРОВАНО",
            show_label=False,
            lines=18,
            elem_id="filtered",
        )

    prompt = gr.Textbox(
        placeholder="промпт",
        show_label=False,
        lines=4,
        elem_id="prompt",
    )

    with gr.Row(elem_id="buttons"):

        start_button = gr.Button("СТАРТ")
        stop_button = gr.Button("СТОП")

    start_button.click(
        fn=run,
        inputs=[source, prompt],
        outputs=filtered,
    )

    stop_button.click(
        fn=stop,
        inputs=[],
        outputs=filtered,
    )