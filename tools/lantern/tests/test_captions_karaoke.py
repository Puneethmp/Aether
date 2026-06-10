"""Audit defect #4 regression: captions highlight the spoken word karaoke-style
(one timed highlight event per word), not the last word of the beat statically.

The fix (commit ea67912) emits one ASS Dialogue line per word in a beat, each
timed to that word's ``[start, end]`` with exactly that word coloured gold.
``test_captions_generation`` already asserts the 3-word case; this pins the
general N-word contract and the "exactly one gold token per line" property.
"""

from __future__ import annotations

import pytest

from lantern.captions import GOLD, render_ass
from lantern.models import WordTiming


def _beat(n: int) -> list[WordTiming]:
    # All within MAX_WORDS_PER_BEAT would split; force a single beat by keeping
    # gaps tiny and grouping ourselves at the render layer.
    return [WordTiming(word=f"w{i}", start=i * 0.3, end=i * 0.3 + 0.25) for i in range(n)]


@pytest.mark.parametrize("n", [1, 2, 3])
def test_n_highlight_events_for_n_word_beat(n: int) -> None:
    groups = [_beat(n)]  # one beat of exactly n words
    ass = render_ass(groups)
    dialogue = [ln for ln in ass.splitlines() if ln.startswith("Dialogue:")]
    assert len(dialogue) == n  # one timed highlight event per word


def test_each_word_line_has_exactly_one_gold_highlight() -> None:
    groups = [_beat(3)]
    ass = render_ass(groups)
    dialogue = [ln for ln in ass.splitlines() if ln.startswith("Dialogue:")]
    for line in dialogue:
        assert line.count(GOLD) == 1  # exactly one word is gold per event


def test_highlight_advances_across_words() -> None:
    # The gold token must differ line-to-line (it tracks the spoken word), proving
    # it is not statically pinned to the last word.
    groups = [_beat(3)]
    dialogue = [ln for ln in render_ass(groups).splitlines() if ln.startswith("Dialogue:")]
    gold_word_per_line = []
    for line in dialogue:
        idx = line.index(GOLD)
        # token follows the gold override's closing brace: ...&H4BB0E8&}word{\c...
        tail = line[idx + len(GOLD):].lstrip("}")
        gold_word_per_line.append(tail.split("{")[0])
    assert gold_word_per_line == ["w0", "w1", "w2"]
