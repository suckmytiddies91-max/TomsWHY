"""Caption cards (style guide §9) to an ASS subtitle file for ffmpeg/libass.

Each card shows 1-3 words. Every word enters at 70 % scale and 60 % opacity and pops to
full size in 4 frames at its start time. Colour roles: so (mint), but (coral), key and
num (amber), default white.

Timings come from the spec today; later they come from ElevenLabs character timestamps.
"""
import json
import sys

PLAY_W, PLAY_H = 1080, 1920
COLOURS = {  # ASS colours are &HAABBGGRR
    None: '&H00FFFFFF',
    'so': '&H00B4E35B',    # #5BE3B4 mint
    'but': '&H005B5EFF',   # #FF5E5B coral
    'key': '&H0034B5FF',   # #FFB534 amber
    'num': '&H0034B5FF',
}
POP_MS = 133
MAX_LINE = 16


def _ts(seconds):
    cs = int(round(seconds * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f'{h}:{m:02d}:{s:02d}.{cs:02d}'


def _split_lines(words):
    """Put a line break before the word that keeps both lines within MAX_LINE chars."""
    text = ' '.join(w[0] for w in words)
    if len(text) <= MAX_LINE or len(words) < 2:
        return set()
    best, best_cost = 1, 10 ** 9
    for i in range(1, len(words)):
        a = len(' '.join(w[0] for w in words[:i]))
        b = len(' '.join(w[0] for w in words[i:]))
        cost = max(a, b)
        if cost < best_cost:
            best, best_cost = i, cost
    return {best}


def build_ass(spec, font_name, font_size=128):
    cards = spec['captions']['cards']
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {PLAY_W}
PlayResY: {PLAY_H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: TOMSWHY,{font_name},{font_size},&H00FFFFFF,&H00FFFFFF,&H2610141A,&H90000000,0,0,0,0,100,100,1,0,1,6,4,2,60,60,{int(PLAY_H * 0.34)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for i, card in enumerate(cards):
        words = card['words']
        start = words[0][1]
        if 'end' in card:
            end = card['end']
        elif i + 1 < len(cards):
            end = cards[i + 1]['words'][0][1]
        else:
            end = start + 1.0
        breaks = _split_lines(words)
        parts = []
        for j, w in enumerate(words):
            text, t = w[0], w[1]
            role = w[2] if len(w) > 2 else None
            rel = int(round((t - start) * 1000))
            pop = (f'{{\\c{COLOURS[role]}\\fscx70\\fscy70\\alpha&H66&'
                   f'\\t({rel},{rel + POP_MS},\\fscx100\\fscy100\\alpha&H00&)}}')
            sep = '\\N' if j in breaks else (' ' if j else '')
            parts.append(f'{sep}{pop}{text}')
        lines.append(f'Dialogue: 0,{_ts(start)},{_ts(end)},TOMSWHY,,0,0,0,,{"".join(parts)}')
    return header + '\n'.join(lines) + '\n'


def main(spec_path, out_path, font_name=None):
    with open(spec_path, encoding='utf-8') as fh:
        spec = json.load(fh)
    font = font_name or spec['captions'].get('font', 'Rubik Black')
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(build_ass(spec, font))
    return out_path


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
