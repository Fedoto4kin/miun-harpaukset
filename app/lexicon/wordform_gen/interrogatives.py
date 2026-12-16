"""Вопросительная частица -go (Grammatika Novak / учебник).

Не runtime: оффлайн WordForm на той же лемме, category=interrogative,
search-only (не в таблице парадигмы).

Правило (учебник 3.04–3.05): -go присоединяется напрямую к готовой
словоформе (личной / падежной). Гармонии гласных не подчиняется
(всегда -go, не -gö): äijägo, hiängo, Kylissägo, oletgo, tervehenägo.
"""

from __future__ import annotations

from typing import Optional

Q_PREFIX = "q_"


def attach_go(form: str) -> Optional[str]:
    """
    Поверхность + -go, либо None если неприменимо.
    Пропускаем аналитику (пробел) и формы, уже оканчивающиеся на -go.
    """
    base = (form or "").strip()
    if not base or " " in base:
        return None
    if base.lower().endswith("go"):
        return None
    return base + "go"


def q_code(base_code: str) -> str:
    return f"{Q_PREFIX}{base_code}"


def q_label_krl(base_name_krl: str) -> str:
    return f"kyžymyš (-go) · {base_name_krl}"


def q_label_ru(base_name_ru: str) -> str:
    return f"вопросит. (-go) · {base_name_ru}"
