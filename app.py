import streamlit as st
from predictor import THRESHOLD, predict, recommendations

st.set_page_config(page_title="Станет ли игра хитом?", page_icon="🎮")
st.title("🎮 Станет ли игра хитом?")
st.caption("Введите характеристики игры, известные до релиза.")

GENRES = ['Action', 'Adventure', 'Horror', 'Platformer', 'Puzzle', 'Racing',
          'RPG', 'Shooter', 'Simulation', 'Sports', 'Strategy', 'Survival']
ENGINES = ['Unity', 'Unreal Engine', 'Godot', 'GameMaker', 'Custom engine', 'Other']

with st.form("game"):
    c1, c2 = st.columns(2)
    genre = c1.selectbox("Жанр", GENRES, index=GENRES.index("RPG"))
    engine = c2.selectbox("Игровой движок", ENGINES)
    year = c1.number_input("Год выпуска", 2000, 2035, 2026, step=1)
    team = c2.number_input("Размер команды", 1, 1000, 15, step=1)
    price = c1.number_input("Цена, $", 0.0, 500.0, 19.99, step=0.5)
    langs = c2.number_input("Количество языков", 1, 50, 5, step=1)
    size = c1.number_input("Размер игры, ГБ", 0.1, 500.0, 5.0, step=0.5)
    age = c2.selectbox("Возрастное ограничение", [3, 7, 12, 16, 18], index=2)
    wish = c1.number_input("Добавления в список желаемого, тыс. (пусто — неизвестно)",
                           0.0, None, None, step=1.0)
    trailer = c2.number_input("Просмотры трейлера, тыс. (пусто — неизвестно)",
                              0.0, None, None, step=1.0)
    k1, k2, k3, k4 = st.columns(4)
    indie = k1.checkbox("Инди", True)
    multi = k2.checkbox("Мультиплеер", True)
    early = k3.checkbox("Ранний доступ")
    pad = k4.checkbox("Контроллеры", True)
    go = st.form_submit_button("Получить прогноз", type="primary")

if go:
    params = {
        "Жанр": genre, "Год выпуска": year, "Инди-игра": int(indie),
        "Размер команды": team, "Цена в долларах": price,
        "Многопользовательский режим": int(multi), "Ранний доступ": int(early),
        "Поддержка контроллеров": int(pad),
        "Количество поддерживаемых языков": langs, "Размер игры (ГБ)": size,
        "Добавления в список желаемого (тыс.)": wish,
        "Просмотры трейлера (тыс.)": trailer,
        "Платформа": "Steam", "Игровой движок": engine,
        "Возрастное ограничение": age,
    }
    # пустые поля -> NaN (модель подставит медиану)
    params = {k: (float("nan") if v is None else v) for k, v in params.items()}

    base, recs = recommendations(params)
    st.divider()
    if base >= THRESHOLD:
        st.success(f"✅ Игра, скорее всего, станет хитом — вероятность {base:.0%}")
    elif base >= 0.3:
        st.warning(f"⚠️ Пограничный случай — вероятность хита {base:.0%}")
    else:
        st.error(f"❌ Хитом, скорее всего, не станет — вероятность {base:.0%}")
    st.progress(min(base, 1.0))

    st.subheader("Рекомендации издателю")
    if recs:
        for desc, p, gain in recs:
            st.write(f"• **{desc}** → {p:.0%} (**{gain:+.0%}**)")
    else:
        st.write("Изменение отдельных параметров заметно не улучшает прогноз.")
    if wish is None or trailer is None:
        st.info("Вишлисты и просмотры трейлера — самые важные признаки модели. "
                "Укажите их для более точного прогноза.")
    st.caption("Прогноз — вероятностная оценка и не гарантирует коммерческий успех. "
               "Рекомендации показывают, как меняется прогноз модели, и не доказывают причинность.")
