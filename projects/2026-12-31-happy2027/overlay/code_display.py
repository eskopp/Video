"""Render a macOS-style terminal with animated Python code and syntax highlighting."""

from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import PythonLexer
from pygments.token import (
    Comment,
    Keyword,
    Literal,
    Name,
    Number,
    Operator,
    Punctuation,
    String,
    Token,
)

COLORS = {
    Token: (204, 204, 204),
    Comment: (106, 115, 125),
    Keyword: (198, 120, 221),
    Keyword.Constant: (198, 120, 221),
    Keyword.Namespace: (198, 120, 221),
    Name: (204, 204, 204),
    Name.Function: (97, 175, 239),
    Name.Class: (229, 192, 123),
    Name.Decorator: (229, 192, 123),
    Name.Builtin: (86, 182, 194),
    String: (152, 195, 121),
    String.Doc: (152, 195, 121),
    Number: (209, 154, 102),
    Number.Integer: (209, 154, 102),
    Number.Float: (209, 154, 102),
    Operator: (86, 182, 194),
    Operator.Word: (198, 120, 221),
    Punctuation: (204, 204, 204),
    Literal.String: (152, 195, 121),
    Literal.Number: (209, 154, 102),
    Name.Builtin.Pseudo: (224, 108, 117),
}

BG_COLOR = (30, 30, 40, 255)
TITLEBAR_COLOR = (45, 45, 55, 255)
HIGHLIGHT_COLOR = (60, 60, 80, 200)
LINENO_COLOR = (100, 100, 120)
CURSOR_COLOR = (204, 204, 204)


def _get_color(token_type):
    while token_type:
        if token_type in COLORS:
            return COLORS[token_type]
        token_type = token_type.parent
    return COLORS[Token]


def _try_load_font(size):
    candidates = [
        "/usr/share/fonts/TTF/JetBrainsMono-Regular.ttf",
        "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "/usr/share/fonts/noto/NotoSansMono-Regular.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


class CodeOverlay:
    def __init__(self, width: int, height: int, code: str, font_size: int = 20):
        self.width = width
        self.height = height
        self.code = code
        self.lines = code.split("\n")
        self.font = _try_load_font(font_size)
        self.font_bold = self._try_load_bold(font_size)
        self.font_size = font_size
        self.line_height = int(font_size * 1.5)
        self.lexer = PythonLexer()
        self._tokenize()
        self.titlebar_h = 36
        self.padding_top = 12
        self.padding_left = 16
        self.lineno_width = int(self.font.getlength("999") + self.font.getlength(" "))

    def _try_load_bold(self, size):
        candidates = [
            "/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf",
            "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        ]
        for path in candidates:
            try:
                return ImageFont.truetype(path, size)
            except (OSError, IOError):
                continue
        return self.font

    def _tokenize(self):
        self.token_lines = []
        current_line = []
        tokens = list(self.lexer.get_tokens(self.code))
        for tok_type, tok_value in tokens:
            parts = tok_value.split("\n")
            for i, part in enumerate(parts):
                if part:
                    current_line.append((tok_type, part))
                if i < len(parts) - 1:
                    self.token_lines.append(current_line)
                    current_line = []
        if current_line:
            self.token_lines.append(current_line)

    def render_frame(
        self,
        chars_visible: int,
        highlight_line: int | None = None,
        scroll_offset: float = 0.0,
        filename: str = "happy_2027.py",
    ) -> bytes:
        img = Image.new("RGBA", (self.width, self.height), BG_COLOR)
        draw = ImageDraw.Draw(img)

        # titlebar
        draw.rectangle(
            [0, 0, self.width, self.titlebar_h], fill=TITLEBAR_COLOR
        )
        dot_y = self.titlebar_h // 2
        for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            draw.ellipse(
                [14 + i * 22, dot_y - 6, 14 + i * 22 + 12, dot_y + 6],
                fill=color,
            )

        title_bbox = self.font.getbbox(filename)
        title_w = title_bbox[2] - title_bbox[0]
        draw.text(
            ((self.width - title_w) // 2, (self.titlebar_h - self.font_size) // 2),
            filename,
            fill=(180, 180, 190),
            font=self.font,
        )

        content_top = self.titlebar_h + self.padding_top
        visible_lines = (self.height - content_top) // self.line_height + 1

        scroll_line = int(scroll_offset)
        sub_pixel = scroll_offset - scroll_line

        char_count = 0
        cursor_pos = None

        for vi in range(visible_lines + 1):
            line_idx = scroll_line + vi
            if line_idx < 0 or line_idx >= len(self.token_lines):
                continue

            y = content_top + vi * self.line_height - int(sub_pixel * self.line_height)
            if y < content_top - self.line_height or y > self.height:
                continue

            if highlight_line is not None and line_idx == highlight_line:
                draw.rectangle(
                    [0, y - 2, self.width, y + self.line_height - 2],
                    fill=HIGHLIGHT_COLOR,
                )

            draw.text(
                (self.padding_left, y),
                f"{line_idx + 1:>3}",
                fill=LINENO_COLOR,
                font=self.font,
            )

            x = self.padding_left + self.lineno_width
            line_chars_start = char_count

            for tok_type, tok_value in self.token_lines[line_idx]:
                for ch in tok_value:
                    if char_count >= chars_visible:
                        cursor_pos = (x, y)
                        break
                    color = _get_color(tok_type)
                    draw.text((x, y), ch, fill=color, font=self.font)
                    ch_w = self.font.getlength(ch)
                    x += ch_w
                    char_count += 1
                if char_count >= chars_visible:
                    break

            if char_count < chars_visible:
                char_count += 1

        if cursor_pos:
            cx, cy = cursor_pos
            draw.rectangle(
                [cx, cy, cx + 2, cy + self.font_size],
                fill=CURSOR_COLOR,
            )

        arr = np.array(img)
        return arr.tobytes()

    def total_chars(self) -> int:
        total = 0
        for tokens in self.token_lines:
            for _, val in tokens:
                total += len(val)
            total += 1
        return total

    def line_for_char(self, char_idx: int) -> int:
        count = 0
        for i, tokens in enumerate(self.token_lines):
            for _, val in tokens:
                count += len(val)
            count += 1
            if count > char_idx:
                return i
        return len(self.token_lines) - 1

    def scroll_for_line(self, line_idx: int, visible_lines: int) -> float:
        content_top = self.titlebar_h + self.padding_top
        vis = (self.height - content_top) // self.line_height
        if line_idx < vis // 2:
            return 0.0
        return max(0.0, float(line_idx - vis // 2))
