"""Reusable Gradio component for the processed video stream."""

from pathlib import Path

from gradio import HTML

from gradio.events import Dependency

class LiveVideoPlayer(HTML):
    """Place the live preview anywhere inside a Gradio Blocks layout."""

    def __init__(self, *, source=False, **kwargs):
        endpoint = '/api/source.webm' if source else '/api/live.webm'
        super().__init__(
            html_template=(
                f'<video data-stream="{endpoint}" muted autoplay playsinline controls '
                'style="width:100%;max-width:800px"></video>'
                 '<div class="playback">'
                '<button type="button" data-action="play">Воспроизвести</button>'
                '<button type="button" data-action="pause">Пауза</button>'
                '</div><p role="status"></p>' 
            ),
            css_template=(".playback {display:grid;gap:.4rem}"
                          ".playback button {padding:.5rem;border:1px solid currentColor;border-radius:.4rem}"),
            js_on_load=Path(__file__).with_name("player.js").read_text(encoding="utf-8-sig"),
            **kwargs,
        )
    from typing import Callable, Literal, Sequence, Any, TYPE_CHECKING
    from gradio.blocks import Block
    if TYPE_CHECKING:
        from gradio.components import Timer
        from gradio.components.base import Component