"""Reusable Gradio component for the processed video stream."""

from pathlib import Path

from gradio import HTML

from gradio.events import Dependency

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
    from typing import Callable, Literal, Sequence, Any, TYPE_CHECKING
    from gradio.blocks import Block
    if TYPE_CHECKING:
        from gradio.components import Timer
        from gradio.components.base import Component