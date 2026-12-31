<div align="center">

![Обложка](docs/hero.png)

# Кто ты из животных?

**Пять породных тестов характера в одном HTML-файле: кошки, собаки, лошади, кролики и попугаи — 1858 пород и видов с опорой на научные исследования.**

[![Живое демо](https://img.shields.io/badge/демо-▶_k-eer.github.io-D9724B?style=for-the-badge&logo=github&logoColor=white)](https://k-eer.github.io/animal-personality-quiz/)
[![Звёзды](https://img.shields.io/github/stars/k-eer/animal-personality-quiz?style=for-the-badge&logo=github&color=D9724B)](https://github.com/k-eer/animal-personality-quiz/stargazers)
[![Форки](https://img.shields.io/github/forks/k-eer/animal-personality-quiz?style=for-the-badge&logo=github&color=E58A65)](https://github.com/k-eer/animal-personality-quiz/network/members)
[![Коммиты](https://img.shields.io/github/commit-activity/y/k-eer/animal-personality-quiz?style=for-the-badge&logo=github&color=D9724B)](https://github.com/k-eer/animal-personality-quiz/graphs/commit-activity)
[![Последний коммит](https://img.shields.io/github/last-commit/k-eer/animal-personality-quiz?style=for-the-badge&logo=github&color=5C473D)](https://github.com/k-eer/animal-personality-quiz/commits/main)
[![Размер](https://img.shields.io/github/repo-size/k-eer/animal-personality-quiz?style=for-the-badge&color=5C473D)](https://github.com/k-eer/animal-personality-quiz)

[![Тестов: 5](https://img.shields.io/badge/тестов-5-E58A65?style=flat-square)](https://k-eer.github.io/animal-personality-quiz/)
[![Пород и видов: 1858](https://img.shields.io/badge/пород_и_видов-1858-5C473D?style=flat-square)](https://k-eer.github.io/animal-personality-quiz/)
[![Один файл](https://img.shields.io/badge/приложение-один_файл-9cf?style=flat-square)](quiz.html)
[![Сборка не нужна](https://img.shields.io/badge/сборка-не_нужна-success?style=flat-square)](quiz.html)
[![Лицензия](https://img.shields.io/badge/лицензия-MIT-D9724B?style=for-the-badge)](LICENSE)

**[Открыть лендинг →](https://k-eer.github.io/animal-personality-quiz/)** &nbsp;·&nbsp; **[Открыть тест →](https://k-eer.github.io/animal-personality-quiz/quiz.html)** &nbsp;·&nbsp; **[Скачать одним файлом](https://github.com/k-eer/animal-personality-quiz/raw/main/download/animal-personality-quiz.html)**

</div>

---

## Демо

![Анимированное демо: выбор вида, вопросы, результат, каталог](docs/demo.gif)

## Оглавление

- [Что внутри](#что-внутри)
- [Как это работает](#как-это-работает)
- [Научная база](#научная-база)
- [Дизайн и динамика](#дизайн-и-динамика)
- [Быстрый старт](#быстрый-старт)
- [Скриншоты](#скриншоты)
- [Структура проекта](#структура-проекта)
- [Сборка](#сборка)
- [Тесты](#тесты)
- [Данные](#данные)
- [Roadmap](#roadmap)
- [Лицензия](#лицензия)

## Что внутри

| Тест | Записей | Вопросов | Основа шкал |
| --- | --- | --- | --- |
| 🐈 Кошки | 217 | 20 | Feline Five, Fe-BARQ |
| 🐕 Собаки | 563 | 12 | C-BARQ, генетика поведения |
| 🐴 Лошади | 481 | 12 | Horse Personality Questionnaire |
| 🐰 Кролики | 193 | 12 | Ellis 2020, Andersson 2014 |
| 🦜 Попугаи | 404 | 12 | Grant 2024, четыре измерения |

- **Человеческие сценарии** — все вопросы описывают ситуации из жизни человека, а профиль сравнивается с профилями пород
- **Каталог всех записей** с поиском, фильтрами и мини-профилем характера каждой породы
- **Развёрнутый результат**: описание породы, «почему это про тебя», «что это значит в быту», «что говорит наука» и список источников
- **Подбор «Также тебе близки»** — три породы, чей профиль дал бы самые похожие ответы
- **Экспорт карточки в PNG** и шаринг результата через Web Share API
- **Ленивая загрузка фотографий** — каталог на сотни карточек не тормозит
- **Без сервера и сборки** — работает с диска по `file://`, из коробки на GitHub Pages

## Как это работает

```
  24 вопроса                6 шкал характера            вектор профиля
  ┌──────────────────┐      ┌──────────────────┐      ┌──────────────────┐
  │  отвечаешь про    │ ───► │  social  energy  │ ───► │  social = 58     │
  │  себя             │      │  vocal   affect  │      │  energy = 70     │
  │  (сценарии, а не  │      │  curiosity indep │      │  ...             │
  │  «кем вы себя     │      └──────────────────┘      └────────┬─────────┘
  │  считаете»)      │                                       │
  └──────────────────┘                                       ▼
                                                  ┌──────────────────────┐
                                                  │  сравнение ответов   │
                                                  │  с ожиданиями         │
                                                  │  профиля породы       │
                                                  └──────────────────────┘
```

1. Каждый ответ даёт сдвиг по шести шкалам.
2. Ответы складываются в профиль человека — шесть чисел от 0 до 100.
3. Для каждой породы считается, какие ответы дал бы её профиль на те же вопросы, и они сравниваются с вашими; расстояние по шести шкалам служит разрешением ничьих.
4. Ближайшие три профиля — ваш результат. «Совпадение 92 %» — это близость ответов и профилей, **а не вероятность и не «92 % породы»**.
5. Порядок вопросов и вариантов ответа перемешивается при каждой попытке — как настоящие психологические опросники.

## Научная база

| Исследование | Выборка | Что берём |
| --- | --- | --- |
| Litchfield et al. (2017), *PLoS ONE* — «Feline Five» | 2 802 кошки | пять черт кошачьего характера |
| Mikkola et al. (2021), *Animals* | 4 316 кошек, 26 групп | межпородные различия поведения |
| Salonen et al. (2019), *Scientific Reports* | 5 726 кошек | наследуемость признаков 0,4–0,53 |
| Morrill et al. (2022), *Science* | собаки | порода объясняет ~9 % вариации поведения |
| Duffy et al. (2008), C-BARQ | собаки | шкалы C-BARQ |
| Lloyd et al. (2008), HPQ | 1 223 лошади, 8 пород | шкалы лошадиного характера |
| Ellis & Deeming (2020), Andersson et al. (2014) | кролики | смелость, активность, исследовательское поведение |
| Grant, Greenwell & Kolubinski (2024) | ~2 200 попугаев | уверенность, просоциальность, невротичность, игривость |

Проценты совпадения — авторская модель, вдохновлённая этими работами, а не результат самих исследований. Подробности и ссылки — внутри приложения, в блоке «Методика и источники».

## Дизайн и динамика

Интерфейс не статичный: приложение живое, но без ущерба скорости.

- **Живой фон** стартового экрана — плавно дрейфующие градиентные пятна и парящие эмодзи-частицы
- **Каскадное появление** карточек видов, вариантов ответа, карточек каталога — задержка растёт на 28–90 мс
- **Счётчики** — «совпадение 92 %» и значения шкал докручиваются от нуля, а не появляются готовыми
- **Конфетти** на canvas в честь результата
- **Прогресс теста** с мягким свечением
- **Ленивая загрузка фото** со заглушкой на время загрузки и плавным проявлением

Всё это уважает системную настройку `prefers-reduced-motion`: при её включении частицы не создаются, конфетти не запускаются, а счётчики и анимации отключаются. Анимации работают только через `transform` и `opacity`, поэтому вёрстка не прыгает.

## Быстрый старт

```bash
git clone https://github.com/k-eer/animal-personality-quiz.git
cd animal-personality-quiz
```

Открой `quiz.html` в браузере — всё. Сборка, зависимости и сервер не нужны: Tailwind и шрифты подтягиваются с CDN, фотографии пород — из открытых источников (нужен интернет).

## Скриншоты

<table>
  <tr>
    <td width="50%"><img src="docs/screen-start.png" alt="Стартовый экран"></td>
    <td width="50%"><img src="docs/screen-quiz.png" alt="Вопрос теста"></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screen-result.png" alt="Результат"></td>
    <td width="50%"><img src="docs/screen-catalog.png" alt="Каталог пород"></td>
  </tr>
</table>

## Структура проекта

```
animal-personality-quiz/
├── index.html                  # лендинг — его отдаёт GitHub Pages по корню репозитория
├── quiz.html                   # собранное приложение — один файл (тест)
├── landing.html                # исходник лендинга (собирается в index.html)
├── src/animal-quiz/
│   ├── template.html           # разметка и стили
│   ├── engine.js               # движок: вопросы, подбор, каталог, фото, PNG-карточка
│   └── data/                   # cats, dogs, horses, rabbits, parrots + photo_urls
├── scripts/                    # сборка, генераторы данных, тесты, генерация медиа
├── download/                   # готовые сборки и архив исходников
├── docs/                       # скриншоты, hero-обложка, OG-картинка, GIF-демо
└── LICENSE
```

## Сборка

Приложение уже собрано — `quiz.html` — это и есть итоговый файл (та же сборка лежит в `download/animal-personality-quiz.html`). Пересобрать из исходников:

```bash
python3 scripts/build_quiz.py
python3 scripts/update_docs.py   # числа в README и лендинге
python3 scripts/sync_site.py     # index.html <- лендинг, quiz.html <- сборка
```

Скрипт читает `src/animal-quiz/template.html`, подставляет данные видов и движок, затем пишет `download/animal-personality-quiz.html`. Данные — чистый JSON, добавить вид или поправить вопросы можно без знания JS.

Перегенерировать медиа (скриншоты, hero, OG, GIF-демо):

```bash
python3 scripts/make_media.py      # скриншоты, hero-обложка, OG-картинка, GIF-демо
python3 scripts/make_source_zip.py # архив исходников для скачивания
```

## Тесты

```bash
python3 scripts/test_quiz.py      # Playwright: прохождение всех пяти тестов, результат, каталог
python3 scripts/test_dynamics.py  # частицы, каскады, счётчики, конфетти, prefers-reduced-motion
python3 scripts/lint_text.py      # линтер текста: типографика, согласования, падежи, целостность данных
```

Оба теста гоняют настоящий Chromium и завершаются с ненулевым кодом, если движок сломался или в консоли появились ошибки.

## Данные

Каждый вид — отдельный JSON в `src/animal-quiz/data/`:

```json
{
  "id": "cats",
  "nav": "Кошки",
  "icon": "🐈",
  "traitKeys": ["social", "energy", "vocal", "affection", "curiosity", "independence"],
  "traitLabels": { "social": "Социальность", "...": "..." },
  "traitColors": { "social": "#D9724B", "...": "#..." },
  "questions": [
    { "text": "В перепалке я…", "options": [
        { "text": "…", "d": { "social": 12, "energy": -6, "vocal": 0, "affection": 8, "curiosity": 0, "independence": -4 } }
    ]}
  ],
  "breeds": [
    { "id": "siamese", "ru": "Сиамская кошка", "en": "Siamese", "group": "oriental",
      "traits": [88, 92, 96, 74, 90, 62], "origin": "Таиланд", "archetype": "…", "desc": "…" }
  ],
  "filters": [], "scienceIntro": "…", "sources": ["…"]
}
```

Чтобы добавить вид: положи `<id>.json` рядом с остальными, впиши `<id>` в `ORDER` в `scripts/build_quiz.py`, при необходимости добавь фото в `photo_urls.json` и пересобери.

## Roadmap

- [ ] Тёмная тема
- [ ] Радар профиля «ты против породы»
- [ ] Сохранение результата в localStorage
- [ ] PWA-версия для офлайн-прохождения
- [ ] Больше видов

## Лицензия

MIT — см. [LICENSE](LICENSE).

Портретные описания составлены по научным публикациям о личности животных. Фотографии принадлежат их правообладателям и загружаются из Wikimedia Commons и Wikipedia через открытые API.

<div align="center">

**🐾 Пройди тест и узнай, на кого ты похож:**

[![Открыть тест](https://img.shields.io/badge/Открыть_тест-🐾_D9724B?style=for-the-badge)](https://k-eer.github.io/animal-personality-quiz/quiz.html)

</div>
