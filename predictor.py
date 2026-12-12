import joblib
import numpy as np
import pandas as pd

ART = joblib.load("model.joblib")
MODEL, COLUMNS = ART["model"], ART["columns"]

THRESHOLD = 0.5


def predict(params: dict) -> float:
    """params: словарь {название колонки: значение}; отсутствующие -> NaN (импутируются)."""
    row = pd.DataFrame([{c: params.get(c, np.nan) for c in COLUMNS}])
    return float(MODEL.predict_proba(row)[0, 1])


def _prob_many(variants: list[dict]) -> list[float]:
    df = pd.DataFrame([{c: v.get(c, np.nan) for c in COLUMNS} for v in variants])
    return MODEL.predict_proba(df)[:, 1].tolist()


def recommendations(params: dict, top_n: int = 5, min_gain: float = 0.01):
    """Перебирает изменения «управляемых» параметров и возвращает те,
    что сильнее всего повышают вероятность хита."""
    base = predict(params)
    cands = []  # (описание, изменения)

    for p in [0, 4.99, 9.99, 14.99, 19.99, 24.99, 29.99, 39.99]:
        cands.append((f"Поставить цену ${p}", {"Цена в долларах": p}))
    for n in [1, 3, 5, 8, 12, 15]:
        cands.append((f"Количество языков: {n}", {"Количество поддерживаемых языков": n}))
    for key, name in [("Поддержка контроллеров", "поддержку контроллеров"),
                      ("Многопользовательский режим", "мультиплеер"),
                      ("Ранний доступ", "ранний доступ")]:
        for v in (0, 1):
            cands.append((("Добавить " if v else "Убрать ") + name, {key: v}))
    for e in ["Unity", "Unreal Engine", "Godot", "GameMaker", "Custom engine", "Other"]:
        cands.append((f"Сменить движок на {e}", {"Игровой движок": e}))
    for a in [3, 7, 12, 16, 18]:
        cands.append((f"Возрастное ограничение {a}+", {"Возрастное ограничение": a}))
    for k in (1.25, 1.5, 2.0):
        for col, name in [("Добавления в список желаемого (тыс.)", "вишлисты"),
                          ("Просмотры трейлера (тыс.)", "просмотры трейлера")]:
            v = params.get(col)
            if v is not None and not pd.isna(v) and v > 0:
                cands.append((f"Увеличить {name} в {k}×  (маркетинг до релиза)",
                              {col: round(v * k, 1)}))

    variants, kept = [], []
    for desc, ch in cands:
        if all(params.get(k) == v for k, v in ch.items()):
            continue  # ничего не меняется
        kept.append((desc, ch))
        variants.append({**params, **ch})
    probs = _prob_many(variants)

    res = {}
    for (desc, ch), p in zip(kept, probs):
        key = tuple(ch)  # по одному лучшему варианту на параметр
        if p - base >= min_gain and (key not in res or p > res[key][1]):
            res[key] = (desc, p)
    out = sorted(res.values(), key=lambda t: -t[1])[:top_n]
    return base, [(d, p, p - base) for d, p in out]
