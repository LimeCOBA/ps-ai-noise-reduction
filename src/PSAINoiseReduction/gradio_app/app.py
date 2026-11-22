import gradio as gr

from .player import LiveVideoPlayer


with gr.Blocks(title="PS AI Noise Reduction") as demo:
    gr.Markdown("# PS AI Noise Reduction")
    LiveVideoPlayer()
