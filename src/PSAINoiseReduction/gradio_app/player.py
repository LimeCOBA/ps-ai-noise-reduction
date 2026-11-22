"""Reusable Gradio component for the processed video stream."""

from pathlib import Path

from gradio import HTML


class LiveVideoPlayer(HTML):
    """Place the live preview anywhere inside a Gradio Blocks layout."""

    def __init__(self, **kwargs):
        super().__init__(
            html_template=(
                '<video muted autoplay playsinline controls '
                'style="width:100%;max-width:800px"></video>'
                '<p role="status"></p>'
            ),
            js_on_load=Path(__file__).with_name("player.js").read_text(encoding="utf-8-sig"),
            **kwargs,
        )
