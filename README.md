<div align="center">

# 🐾 Какой ты кот по породе?

**Интерактивный тест характера: 20 вопросов, 6 шкал, 79 пород кошек — и разбор результата с опорой на научные исследования.**

[![Онлайн-демо](https://img.shields.io/badge/GitHub_Pages-живое_демо-D9724B?style=for-the-badge&logo=github&logoColor=white)](https://k-eer.github.io/cat-breed-quiz/)
[![Лицензия](https://img.shields.io/badge/Лицензия-MIT-3E2F28?style=for-the-badge)](LICENSE)

![Демонстрация теста](docs/demo.gif)

[![Вопросов: 20](https://img.shields.io/badge/вопросов-20-informational?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Пород: 79](https://img.shields.io/badge/пород-79-orange?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Шкал характера: 6](https://img.shields.io/badge/шкал_характера-6-blueviolet?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Сборка не нужна](https://img.shields.io/badge/сборка-не_нужна-success?style=flat-square)](https://k-eer.github.io/cat-breed-quiz/)
[![Один файл](https://img.shields.io/badge/приложение-один_файл-9cf?style=flat-square)](index.html)

</div>

---

## ✨ Что внутри

- **20 вопросов** — каждый описывает поведенческую ситуацию, а не абстрактное «кем вы себя считаете»
- **6 шкал характера**: социальность, энергия, разговорчивость, тактильность, любопытство, независимость
- **79 пород кошек** с полным анализом характера, происхождением и типом шерсти
- **Каталог всех пород** с поиском, фильтрами и мини-профилем характера каждой породы
- **Реальные фотографии** — TheCatAPI и Wikipedia, с корректной обработкой CORS
- **Перемешивание вопросов и ответов** — порядок никогда не повторяется
- **Развёрнутый результат**: описание породы, «почему это про тебя», «что это значит в быту», «что говорит наука»
- **Экспорт карточки результата в PNG** прямо из браузера
- **Методика и источники** — с честными ограничениями, прямо в интерфейсе

## 🧪 Как это работает

1. Каждый ответ даёт сдвиг по шести шкалам (от −14 до +14 пунктов).
2. Ответы складываются в профиль человека — шесть чисел от 0 до 100.
3. Вычисляется евклидово расстояние между вашим профилем и профилем каждой из 79 пород.
4. Ближайшая порода — результат; «совпадение 94%» — близость профилей, а не вероятность.
5. Порядок вопросов и вариантов ответов перемешивается при каждой попытке — как настоящие психологические опросники.

Шкалы опираются на модель **«Feline Five»** и опросник **Fe-BARQ** — валидированные инструменты измерения кошачьего характера.

## 🔬 Научная база

| Исследование | Выборка | Ключевой вывод |
|---|---|---|
| Litchfield C. A. et al. (2017), *PLoS ONE* | 2 802 кошки | Пять устойчивых факторов кошачьего характера: нейротизм, экстраверсия, доминирование, импульсивность, дружелюбие |
| Mikkola S. et al. (2021), *Animals* | 4 316 кошек, 26 групп пород | Семь факторов поведения; значимые межпородные различия (например, бенгальская — самая активная порода) |
| Salonen M. et al. (2019), *Scientific Reports* | 5 726 кошек | Наследуемость поведенческих признаков 0,4–0,53: порода задаёт склонности, но половина различий — среда |

- [The 'Feline Five': An exploration of personality in pet cats](https://doi.org/10.1371/journal.pone.0183455)
- [Reliability and Validity of Seven Feline Behavior and Personality Traits](https://doi.org/10.3390/ani11071991)
- [Breed differences of heritable behaviour traits in cats](https://doi.org/10.1038/s41598-019-44324-x)

## 🖼 Скриншоты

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

## 🚀 Запуск

Приложение — один HTML-файл, сборка и зависимости на стороне сервера не нужны.

**Вариант 1 — онлайн:** откройте [живое демо на GitHub Pages](https://k-eer.github.io/cat-breed-quiz/).

**Вариант 2 — локально:**

```bash
git clone https://github.com/k-eer/cat-breed-quiz.git
cd cat-breed-quiz
# откройте index.html в браузере
```

Для работы нужны интернет-соединение: Tailwind CDN, шрифты и фотографии подгружаются из сети.

## 🛠 Технологии

- **HTML5 + CSS** — вёрстка и анимации, тёплая «кофейная» палитра
- **Tailwind CSS** (CDN) — быстрая стилизация
- **Vanilla JavaScript** — вся логика теста в одном файле, без фреймворков
- **TheCatAPI + Wikipedia REST API** — фотографии пород с фолбэками
- **images.weserv.nl** — CORS-прокси для экспорта PNG-карточки
- **Canvas API** — генерация карточки результата

## 📁 Структура проекта

```
cat-breed-quiz/
├── index.html            # всё приложение: вопросы, породы, логика, стили
├── docs/
│   ├── demo.gif          # анимированная демонстрация
│   ├── screen-start.png  # скриншоты интерфейса
│   ├── screen-quiz.png
│   ├── screen-result.png
│   └── screen-catalog.png
├── LICENSE
└── README.md
```

## 🗺 Планы

- [ ] Тёмная тема
- [ ] Сравнение своего профиля с несколькими породами на радаре
- [ ] Сохранение результата в localStorage
- [ ] PWA-версия для офлайн-прохождения

## 📄 Лицензия

Проект распространяется по лицензии [MIT](LICENSE).

<div align="center">

**🐱 Пройди тест и узнай, на какую породу ты похож:**

[![Открыть тест](https://img.shields.io/badge/Открыть_тест-🐾_D9724B?style=for-the-badge)](https://k-eer.github.io/cat-breed-quiz/)

</div>
