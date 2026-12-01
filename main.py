import base64
from urllib.parse import quote

import streamlit as st

# Подбор фильма на вечер.
# Основа — учебный планировщик путешествий, логика переделана под кино:
# жанр, компания, возраст, свободное время -> персональная подборка.

st.set_page_config(page_title="Кино-вечер", page_icon="🎬")


def get_base64_of_bin_file(bin_file):
    with open(bin_file, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


try:
    bin_str = get_base64_of_bin_file("cinema.png")

    st.html(f"""
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    .st-key-movie {{
        background-color: #fffaf2 !important;
        padding: 40px !important;
        border-radius: 24px !important;
        box-shadow: 0px 12px 40px rgba(0,0,0,0.45) !important;
        max-width: 620px !important;
        margin: 40px auto !important;
        border: none !important;
    }}

    .st-key-movie p,
    .st-key-movie label,
    .st-key-movie h1,
    .st-key-movie h2,
    .st-key-movie h3 {{
        color: #1f1720 !important;
        font-weight: 500 !important;
    }}
    </style>
    """)

except FileNotFoundError:
    st.warning("Файл с фоновым изображением не найден. Проверь имя файла.")


# Фильмы: жанр -> компания -> (название, год, длительность в минутах, описание)
MOVIES = {
    "Комедия": {
        "С друзьями": ("Мальчишник в Вегасе", 2009, 100, "друзья ищут жениха после безумной ночи"),
        "С семьёй": ("Один дома", 1990, 103, "Кевин в одиночку защищает дом от грабителей"),
        "Один / одна": ("Однажды в Голливуде", 2019, 161, "актёр и его дублёр в Лос-Анджелесе 1969 года"),
    },
    "Фантастика": {
        "С друзьями": ("Назад в будущее", 1985, 116, "подросток случайно улетает на 30 лет назад"),
        "С семьёй": ("ВАЛЛ-И", 2008, 98, "маленький робот-уборщик спасает человечество"),
        "Один / одна": ("Интерстеллар", 2014, 169, "путешествие сквозь червоточину ради спасения Земли"),
    },
    "Приключения": {
        "С друзьями": ("Пираты Карибского моря: Проклятие Чёрной жемчужины", 2003, 143,
                       "капитан Джек Воробей и проклятые пираты"),
        "С семьёй": ("Как приручить дракона", 2010, 98, "викинг подружился с драконом"),
        "Один / одна": ("Жизнь Пи", 2012, 127, "юноша и тигр в одной лодке посреди океана"),
    },
    "Детектив": {
        "С друзьями": ("Достать ножи", 2019, 130, "загадочная смерть писателя и эксцентричный сыщик"),
        "С семьёй": ("Шерлок Холмс", 2009, 128, "Холмс и Ватсон против тайного ордена"),
        "Один / одна": ("Остров проклятых", 2010, 138, "расследование в клинике на острове"),
    },
    "Мультфильм": {
        "С друзьями": ("Человек-паук: Через вселенные", 2018, 117, "Майлз Моралес и пауки из других миров"),
        "С семьёй": ("Тайна Коко", 2017, 105, "мальчик попадает в Страну мёртвых"),
        "Один / одна": ("Унесённые призраками", 2001, 125, "девочка в мире духов"),
    },
}

# Короткие фильмы для тех, у кого мало времени
SHORT_PICKS = {
    "Комедия": ("Мистер Бин (сериал, 1 серия)", 1990, 25),
    "Фантастика": ("Любовь, смерть и роботы (1 серия)", 2019, 15),
    "Приключения": ("Время приключений (1 серия)", 2010, 11),
    "Детектив": ("Скуби-Ду, где ты! (1 серия)", 1969, 22),
    "Мультфильм": ("Особое задание Дага", 2009, 5),
}

SNACKS = {
    "Комедия": "🍿 попкорн с карамелью",
    "Фантастика": "🥤 лимонад и чипсы",
    "Приключения": "🍕 пицца",
    "Детектив": "☕ какао и печенье",
    "Мультфильм": "🍪 печенье и молоко",
}


def kinopoisk_link(title):
    return "https://www.kinopoisk.ru/index.php?kp_query=" + quote(title)


with st.container(border=True, key="movie"):

    st.title("🎬 Кино-вечер")
    st.write("Ответь на пару вопросов — и я подберу фильм на сегодня.")

    name = st.text_input("Как тебя зовут?", placeholder="Например, Аня")

    genre = st.selectbox(
        "Какой жанр хочется?",
        list(MOVIES.keys())
    )

    company = st.selectbox(
        "С кем смотришь?",
        ["С друзьями", "С семьёй", "Один / одна"]
    )

    age = st.slider("Сколько тебе лет?", 6, 80, 15)

    free_time = st.slider(
        "Сколько у тебя свободного времени (в минутах)?",
        10,
        240,
        120,
        5
    )

    button = st.button("🎥 Подобрать фильм")

    if button:
        name = name.strip() or "Друг"
        title, year, minutes, about = MOVIES[genre][company]

        # Возрастные ограничения
        if age < 12 and genre in ("Детектив",) and company != "С семьёй":
            st.warning("Этот детектив может быть страшноват — вот вариант для всей семьи 👨‍👩‍👧")
            title, year, minutes, about = MOVIES[genre]["С семьёй"]
        elif age < 16 and title in ("Мальчишник в Вегасе", "Остров проклятых", "Однажды в Голливуде"):
            st.warning("Этот фильм 18+ — подберу похожий, но помягче 🙂")
            title, year, minutes, about = MOVIES["Приключения"][company]

        # Хватит ли времени
        if free_time < 30:
            title, year, minutes = SHORT_PICKS[genre]
            about = "времени мало — вот что-то короткое"
            mood = "⚡ Быстрый перерыв"
        elif free_time < minutes:
            mood = f"⏳ Фильм идёт {minutes} мин — можно досмотреть завтра"
        else:
            mood = "✅ Времени хватит с запасом"

        st.info(f"{genre} | {company} | {free_time} мин")

        st.success(
            f"**{name}, сегодня смотрим «{title}» ({year})**\n\n"
            f"{about}.\n\n"
            f"{mood}. А к фильму — {SNACKS[genre]}!"
        )

        st.subheader("🌟 Что дальше?")

        col1, col2 = st.columns(2)

        with col1:
            st.link_button(
                "🔎 Найти на Кинопоиске",
                kinopoisk_link(title),
                use_container_width=True
            )

        with col2:
            st.link_button(
                "🎟️ Афиша кинотеатров",
                "https://afisha.yandex.ru/moscow/cinema",
                use_container_width=True
            )
