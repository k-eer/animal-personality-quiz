<div align="center">

# Кто ты из животных?

**Пять породных тестов характера в одном HTML-файле: кошки, собаки, лошади, кролики и попугаи — 742 породы и вида с опорой на научные исследования.**

[![Онлайн-демо](https://img.shields.io/badge/GitHub_Pages-живое_демо-D9724B?style=for-the-badge&logo=github&logoColor=white)](https://k-eer.github.io/cat-breed-quiz/)
[![Лицензия](https://img.shields.io/badge/Лицензия-MIT-3E2F28?style=for-the-badge)](LICENSE)

[![Тестов: 5](https://img.shields.io/badge/тестов-5-informational?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Пород и видов: 742](https://img.shields.io/badge/пород_и_видов-742-orange?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Один файл](https://img.shields.io/badge/приложение-один_файл-9cf?style=flat-square)](index.html)

</div>

---

## Что внутри

| Тест | Записей | Вопросов | Основа шкал |
| --- | --- | --- | --- |
| Кошки | 79 | 20 | Feline Five, Fe-BARQ |
| Собаки | 563 | 12 | C-BARQ, генетика поведения |
| Лошади | 40 | 12 | Horse Personality Questionnaire |
| Кролики | 30 | 12 | Ellis 2020, Andersson 2014 |
| Попугаи | 30 | 12 | Grant 2024, четыре измерения |

- **Человеческие сценарии** — все вопросы описывают ситуации из жизни человека, профиль сравнивается с профилями пород
- **Каталог всех записей** с поиском, фильтрами и мини-профилем характера каждой породы
- **Развёрнутый результат**: описание породы, «почему это про тебя», «что это значит в быту», «что говорит наука» и список источников
- **Подбор «Также тебе близки»** — три ближайших профиля по евклидову расстоянию
- **Экспорт карточки в PNG** и шаринг результата
- **Ленивая загрузка фотографий** — каталог на сотни карточек не тормозит

## Научная база

- **Кошки**: Litchfield et al. (2017) «Feline Five»; Mikkola et al. (2021); Salonen et al. (2019)
- **Собаки**: Morrill et al. (2022) — порода объясняет около 9% вариации поведения; Duffy et al. (2008) по C-BARQ
- **Лошади**: Lloyd et al. (2008) Horse Personality Questionnaire — 1223 лошади, восемь пород
- **Кролики**: Ellis (2020); Andersson et al. (2014) — смелость, активность, исследовательское поведение
- **Попугаи**: Grant, Greenwell, Kolubinski (2024) — уверенность, просоциальность, невротичность, игривость

## Собаки: полный список

`dogs.json` содержит 563 записи — все породы, разновидности и типы из
[списка пород собак Википедии](https://en.wikipedia.org/wiki/List_of_dog_breeds),
плюс несколько вручную описанных пород. Русские названия взяты из таблицы FCI,
для остальных используется перевод/транслитерация. Профили редких пород
оценочные (по группе FCI), что указано в каталоге.

## Структура репозитория

```
index.html                     готовое приложение (один файл, его же отдаёт GitHub Pages)
src/animal-quiz/               исходники: шаблон, движок, данные по видам
scripts/                       сборка и генераторы данных
download/                      готовые сборки и архив исходников
docs/                          скриншоты
```

![Стартовый экран](docs/screen-start.png)

![Вопрос теста](docs/screen-quiz.png)

![Результат](docs/screen-result.png)

![Каталог](docs/screen-catalog.png)

## Сборка

Сайт — один файл, сборка не нужна: откройте `index.html` или включите GitHub Pages.
Для пересборки из исходников:

```bash
python3 scripts/build_quiz.py
```

Скрипт читает `src/animal-quiz/template.html`, подставляет данные видов
(`__SPECIES_DATA__`) и движок (`__ENGINE__`) и пишет
`download/animal-personality-quiz.html`. Данные — чистый JSON, добавить вид
или поправить вопросы можно без знания JS.

## Проверка

```bash
python3 scripts/test_quiz.py   # Playwright: прохождение всех пяти тестов, каталог, ошибки JS
```

## Лицензия

MIT — см. [LICENSE](LICENSE).
