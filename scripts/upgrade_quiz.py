# -*- coding: utf-8 -*-
"""Собирает научную версию теста: 20 вопросов, 6 шкал, 79 пород с анализом характера."""
import json, re, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from breed_texts import DESC, EXTRA

SRC = pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-fixed.html'
DST = pathlib.Path(__file__).resolve().parent.parent / 'download/cat-breed-quiz-science.html'
html = SRC.read_text(encoding="utf-8")


def d(s=0, e=0, v=0, a=0, c=0, i=0):
    return {"social": s, "energy": e, "vocal": v, "affection": a, "curiosity": c, "independence": i}


QUESTIONS = [
    {"text": "Вы одни дома, и в дверь звонит незнакомый курьер. Что вы делаете?",
     "options": [
         {"text": "Открываю сразу и легко вступаю в разговор", "d": d(12, 0, 0, 0, 0, -8)},
         {"text": "Открываю, но общаюсь коротко и по делу", "d": d(2, 0, 0, 0, 0, 4)},
         {"text": "Сначала смотрю в глазок и решаю, открывать ли", "d": d(-4, 0, 0, 0, 0, 8)},
         {"text": "Не открываю: пусть оставит у двери", "d": d(-12, 0, 0, 0, 0, 14)},
     ]},
    {"text": "Как выглядит ваш идеальный выходной?",
     "options": [
         {"text": "Гости, движение, новые места и впечатления", "d": d(10, 12, 0, 0, 8, 0)},
         {"text": "Прогулка и уютный вечер рядом с близким человеком", "d": d(2, 2, 0, 12, 0, 0)},
         {"text": "Тишина, книга, плед и минимум контактов", "d": d(-6, -12, 0, 2, 0, 8)},
         {"text": "Своё дело или хобби, чтобы никто не дёргал", "d": d(-2, 4, 0, 0, 4, 12)},
     ]},
    {"text": "К вам неожиданно заглянули гости. Первая реакция:",
     "options": [
         {"text": "Ставлю чайник и с радостью завожу беседу", "d": d(12, 2, 6, 4, 0, -6)},
         {"text": "Встречаю вежливо, но без энтузиазма", "d": d(0, -2, 0, 0, 0, 6)},
         {"text": "Напрягаюсь: незваные визиты нарушают мои границы", "d": d(-12, -4, -4, -6, 0, 12)},
         {"text": "Предлагаю куда-нибудь выбраться или придумать активность", "d": d(6, 8, 2, 0, 2, -2)},
     ]},
    {"text": "Как вы относитесь к объятиям и тактильному контакту?",
     "options": [
         {"text": "Обожаю, могу обниматься бесконечно", "d": d(4, -6, 0, 14, 0, -12)},
         {"text": "Только с самыми близкими и по настроению", "d": d(-2, 0, 0, 4, 0, 6)},
         {"text": "Некогда обниматься — вокруг столько интересного", "d": d(2, 10, 0, -10, 8, 4)},
         {"text": "Предпочитаю быть рядом, но без лишних прикосновений", "d": d(-8, -4, -4, -12, 0, 10)},
     ]},
    {"text": "В комнате появилась закрытая коробка или новая вещь. Вы...",
     "options": [
         {"text": "Сразу изучаю её со всех сторон", "d": d(2, 6, 2, 0, 14, 0)},
         {"text": "Аккуратно проверю, когда никто не смотрит", "d": d(-4, 0, -2, 0, 6, 8)},
         {"text": "Позову кого-нибудь, чтобы открыть вместе", "d": d(10, 4, 4, 2, 6, -4)},
         {"text": "Пройду мимо: не моё — не важно", "d": d(-6, -8, -4, 0, -14, 6)},
     ]},
    {"text": "Насколько вам свойственно проговаривать эмоции вслух?",
     "options": [
         {"text": "Комментирую всё подряд — молчать не про меня", "d": d(8, 4, 14, 4, 2, -6)},
         {"text": "Люблю содержательные разговоры с интересными людьми", "d": d(6, 2, 6, 4, 4, 0)},
         {"text": "Говорю мало, но точно и по делу", "d": d(-2, -2, -10, 0, 2, 6)},
         {"text": "Предпочитаю выразительные взгляды вместо слов", "d": d(-8, -4, -14, -2, -2, 10)},
     ]},
    {"text": "Ваш уровень энергии в обычный будний день:",
     "options": [
         {"text": "Моторчик: успеваю всё, и вечером ещё есть заряд", "d": d(4, 14, 4, 0, 6, 2)},
         {"text": "Волнами: всплеск вдохновения, потом отдых", "d": d(2, 4, 2, 4, 4, 2)},
         {"text": "Ровный, спокойный темп без суеты", "d": d(0, -8, -2, 4, -2, 4)},
         {"text": "Режим энергосбережения: комфорт прежде всего", "d": d(-4, -14, -4, 6, -6, 6)},
     ]},
    {"text": "Что-то пошло не по плану. Ваша обычная реакция:",
     "options": [
         {"text": "Азартно импровизирую и ищу нестандартный выход", "d": d(2, 10, 2, 0, 10, 4)},
         {"text": "Выдыхаю: всё утрясётся, не стоит нервничать", "d": d(0, -10, -2, 4, -4, 4)},
         {"text": "Обсуждаю случившееся с близкими и ищу решение вместе", "d": d(10, 4, 8, 4, 2, -6)},
         {"text": "Молча беру ситуацию в свои руки", "d": d(-6, 2, -4, -2, 2, 12)},
     ]},
    {"text": "Как вы ведёте себя в совершенно новой компании?",
     "options": [
         {"text": "Быстро становлюсь душой компании", "d": d(14, 6, 8, 4, 4, -8)},
         {"text": "Нахожу одного-двух приятных собеседников", "d": d(4, 0, 2, 8, 2, 0)},
         {"text": "Присматриваюсь с безопасной дистанции", "d": d(-10, -2, -4, -2, 4, 10)},
         {"text": "Ищу интересное занятие, а не разговоры", "d": d(2, 8, 0, -4, 10, 4)},
     ]},
    {"text": "Что для вас важнее всего в отношениях с близкими?",
     "options": [
         {"text": "Постоянная нежность и чувство, что мы вместе", "d": d(4, -2, 2, 14, 0, -10)},
         {"text": "Живой диалог, шутки и эмоциональное понимание", "d": d(10, 4, 10, 6, 2, -4)},
         {"text": "Уважение к личному пространству и доверие", "d": d(-8, -2, -6, -6, 0, 14)},
         {"text": "Совместные приключения и новые впечатления", "d": d(6, 10, 4, 4, 10, 0)},
     ]},
    {"text": "Ваша главная суперсила в жизни — это...",
     "options": [
         {"text": "Сохранять спокойствие и достоинство в любой ситуации", "d": d(-6, -8, -6, -2, -2, 10)},
         {"text": "Заряжать окружающих энергией и идеями", "d": d(8, 12, 6, 2, 6, -2)},
         {"text": "Создавать вокруг тепло, уют и мягкость", "d": d(6, -8, 2, 14, 0, -8)},
         {"text": "Замечать детали и находить выход из головоломок", "d": d(-2, 6, 2, -2, 14, 6)},
     ]},
    {"text": "Как обычно проходит ваше утро?",
     "options": [
         {"text": "Сразу вскакиваю и берусь за дела", "d": d(2, 10, 2, 0, 2, 0)},
         {"text": "Просыпаюсь долго, но потом включаюсь", "d": d(0, 2, 0, 2, 0, 0)},
         {"text": "Люблю тихое утро с ритуалами и без спешки", "d": d(0, -4, -2, 4, 0, 6)},
         {"text": "Утро — лучшее время для уединения", "d": d(-4, -6, -4, 0, 0, 8)},
     ]},
    {"text": "Какая игра вам ближе?",
     "options": [
         {"text": "Активные игры, соревнования, движение", "d": d(6, 12, 4, 2, 4, 0)},
         {"text": "Головоломки, стратегии, задачи на смекалку", "d": d(-2, 4, 0, 0, 12, 2)},
         {"text": "Спокойные игры в компании близких", "d": d(8, 4, 2, 6, 2, -2)},
         {"text": "Предпочитаю наблюдать со стороны", "d": d(-4, -6, -2, -2, 0, 8)},
     ]},
    {"text": "Как вы переносите одиночество?",
     "options": [
         {"text": "Плохо: быстро ищу общество или звонок близкому", "d": d(12, 2, 4, 8, 0, -8)},
         {"text": "Нормально, если есть чем заняться", "d": d(-2, 2, 0, 0, 4, 6)},
         {"text": "Хорошо: восстанавливаюсь и думаю", "d": d(-8, -2, -4, -2, 0, 12)},
         {"text": "Тревожно: без людей быстро становится не по себе", "d": d(6, 0, 2, 6, 0, -6)},
     ]},
    {"text": "Как вы реагируете на перемены?",
     "options": [
         {"text": "Обожаю перемены — они дают энергию", "d": d(2, 8, 2, 0, 12, 0)},
         {"text": "Привыкаю постепенно, в своём темпе", "d": d(0, 0, 0, 0, 4, 6)},
         {"text": "Перемены меня утомляют", "d": d(-2, -6, -2, 2, -2, 2)},
         {"text": "Меняю всё сам(а), когда считаю нужным", "d": d(-2, 6, 0, 0, 4, 10)},
     ]},
    {"text": "Как вы относитесь к путешествиям и новым местам?",
     "options": [
         {"text": "Люблю новые места и легко ориентируюсь", "d": d(2, 8, 2, 0, 12, 0)},
         {"text": "Нравится, если маршрут хорошо организован", "d": d(0, 2, 0, 2, 2, 4)},
         {"text": "Предпочитаю знакомые и проверенные места", "d": d(0, -4, -2, 4, -8, 0)},
         {"text": "Дом лучше любых путешествий", "d": d(-4, -6, -2, 2, -4, 6)},
     ]},
    {"text": "Во время конфликта вы скорее...",
     "options": [
         {"text": "Иду на примирение и сглаживаю углы", "d": d(8, 0, 2, 6, 0, -2)},
         {"text": "Громко выясняю отношения и объясняю позицию", "d": d(2, 4, 10, 0, 0, -4)},
         {"text": "Ухожу, чтобы остыть, и возвращаюсь к разговору позже", "d": d(-6, -2, -4, -2, 0, 10)},
         {"text": "Уступаю, лишь бы не ссориться", "d": d(4, -2, 0, 6, 0, -4)},
     ]},
    {"text": "Как вы относитесь к порядку и ритуалам?",
     "options": [
         {"text": "Люблю ритуалы: они дают ощущение контроля", "d": d(0, -4, 0, 2, 0, 6)},
         {"text": "Порядок — по настроению, главное не скука", "d": d(0, 2, 0, 0, 4, 0)},
         {"text": "Хаос меня даже бодрит", "d": d(2, 8, 2, 0, 2, -2)},
         {"text": "Стараюсь контролировать всё, что происходит", "d": d(-2, 2, 0, 0, 0, 8)},
     ]},
    {"text": "Насколько вы внимательны к мелочам?",
     "options": [
         {"text": "Замечаю детали, которые другие пропускают", "d": d(-2, 2, 0, 0, 12, 2)},
         {"text": "Вижу общую картину, а не мелочи", "d": d(4, 6, 2, 2, 0, 0)},
         {"text": "Детали утомляют, стараюсь не зацикливаться", "d": d(0, -4, -2, 0, -2, 4)},
         {"text": "Замечаю прежде всего состояние людей", "d": d(6, 0, 0, 8, 2, 0)},
     ]},
    {"text": "Какой дом вам ближе?",
     "options": [
         {"text": "Открытый, с гостями и постоянным движением", "d": d(12, 6, 4, 2, 2, -4)},
         {"text": "Уютный и тёплый, для двоих", "d": d(4, -2, 2, 12, 0, -2)},
         {"text": "Просторный, с зонами, где можно уединиться", "d": d(-4, 0, -2, 2, 0, 10)},
         {"text": "Полный игрушек, задач и развлечений", "d": d(2, 8, 2, 0, 10, 2)},
     ]},
]

FACTS = {
    "abyssinian": ["В исследовании 4 316 кошек и 26 групп пород абиссинская показала самый низкий уровень страха (Mikkola et al., 2021)."],
    "russian_blue": ["В том же исследовании русская голубая оказалась самой боязливой породой — это согласуется с её репутацией сдержанной и осторожной кошки (Mikkola et al., 2021)."],
    "turkish_van": ["Турецкий ван показал самый высокий уровень агрессии к людям и самый низкий — общительности с другими кошками (Mikkola et al., 2021)."],
    "american_curl": ["Американский кёрл, напротив, продемонстрировал самый низкий уровень агрессии к людям среди изученных пород (Mikkola et al., 2021)."],
    "oriental_shorthair": ["Ориентальная короткошёрстная лидирует по общительности с другими кошками (Mikkola et al., 2021)."],
    "siamese": ["Сиамская и балийская породы — самые общительные с людьми и лидеры по частоте чрезмерного вылизывания (Mikkola et al., 2021)."],
    "balinese": ["Сиамская и балийская породы — самые общительные с людьми и лидеры по частоте чрезмерного вылизывания (Mikkola et al., 2021)."],
    "persian": ["Персидская и экзотическая короткошёрстная — наименее активные и наименее общительные с людьми породы из изученных (Mikkola et al., 2021)."],
    "exotic_shorthair": ["Персидская и экзотическая короткошёрстная — наименее активные и наименее общительные с людьми породы из изученных (Mikkola et al., 2021)."],
    "bengal": ["Бенгальская — самая активная и игривая порода в исследовании Mikkola et al. (2021)."],
    "norwegian_forest": ["Норвежская лесная чаще других пород имела проблемы с лотком в исследовании Mikkola et al. (2021)."],
    "korat": ["Корат — порода с наименьшей частотой проблем с лотком (Mikkola et al., 2021)."],
}

# --- 1. Вопросы -------------------------------------------------------------
m = re.search(r"        const QUESTIONS = \[.*?\n        \];\n", html, re.S)
if not m:
    raise SystemExit("QUESTIONS block not found")
qs_js = "        const QUESTIONS = " + json.dumps(QUESTIONS, ensure_ascii=False, indent=8).replace("\n", "\n        ") + ";\n"
html = html[:m.start()] + qs_js + html[m.end():]

# --- 2. Породы --------------------------------------------------------------
m = re.search(r"        const RAW_BREEDS = \[.*?\n        \];\n", html, re.S)
if not m:
    raise SystemExit("RAW_BREEDS block not found")
raw_js = m.group(0)
# JS-массив записан в одинарных кавычках — разбираем его через Node
import subprocess
node_code = rf"""
const fs = require('fs');
const s = fs.readFileSync({str(SRC)!r}, 'utf8');
const m = s.match(/const RAW_BREEDS = (\[[\s\S]*?\n        \]);/);
console.log(JSON.stringify(eval(m[1])));
"""
data = json.loads(subprocess.check_output(["node", "-e", node_code]))
for row in data:
    if row[0] not in DESC:
        raise SystemExit("no description for " + row[0])
    row[8] = DESC[row[0]] + " " + EXTRA.get(row[0], "")
new_raw = "        const RAW_BREEDS = " + json.dumps(data, ensure_ascii=False, indent=8).replace("\n", "\n        ") + ";\n"
html = html[:m.start()] + new_raw + html[m.end():]

# --- 3. BREED_FACTS ---------------------------------------------------------
anchor = "        const BREEDS = RAW_BREEDS.map"
facts_js = (
    "        // Научные факты, найденные в исследовании Mikkola et al. (2021)\n"
    "        const BREED_FACTS = " + json.dumps(FACTS, ensure_ascii=False, indent=8).replace("\n", "\n        ") + ";\n\n"
)
html = html.replace(anchor, facts_js + anchor, 1)

# --- 4. Тексты на стартовом экране ------------------------------------------
html = html.replace("Ответь на <strong class=\"text-espresso-900\">10 вопросов</strong>",
                    "Ответь на <strong class=\"text-espresso-900\">20 вопросов</strong>", 1)
html = html.replace("Пройти тест (10 вопросов)", "Пройти тест (20 вопросов)", 1)
html = html.replace("Точный % совпадения и топ-3 породы", "Точный % совпадения, топ-3 породы и научный разбор", 1)

method = """
            <details class="text-left bg-cream-100/70 border border-cream-200/70 rounded-2xl p-4 mb-7">
                <summary class="cursor-pointer text-sm font-bold text-espresso-900 select-none">На чём основан тест</summary>
                <div class="mt-3 space-y-2 text-xs text-espresso-800 leading-relaxed">
                    <p><strong>20 вопросов, 6 шкал, 79 пород.</strong> Каждый вопрос — поведенческая ситуация, а не абстрактное «кем вы себя считаете».</p>
                    <p>Шесть шкал: социальность к людям, энергия и игривость, разговорчивость, тактильность, любопытство, независимость. Они опираются на «большую пятёрку» кошачьего характера (Litchfield et al., 2017) и опросник Fe-BARQ, где устойчиво выделяются социабельность, активность/игривость, страх и агрессия к людям (Mikkola et al., 2021).</p>
                    <p>Ответы складываются в профиль по шести шкалам от 0 до 100, затем вычисляется евклидово расстояние до профиля каждой из 79 пород. «Совпадение 88%» — это близость профилей, а не вероятность.</p>
                    <p class="text-espresso-700/80">Это развлекательный тест, а не валидированный психологический инструмент. Порода задаёт склонности, но не определяет характер конкретной кошки: наследуемость поведенческих признаков оценивают в 0,4–0,53, то есть значительная часть различий — среда и опыт (Salonen et al., 2019).</p>
                    <p class="text-[11px] text-espresso-700/70 pt-1">Источники: Litchfield C.A. et al. (2017) PLoS ONE 12(8): e0183455; Mikkola S. et al. (2021) Animals 11(7): 1991; Salonen M. et al. (2019) Scientific Reports 9: 7949.</p>
                </div>
            </details>
"""
anchor = '            </div>\n            <div class="space-y-3">'
if anchor not in html:
    raise SystemExit("start-screen anchor not found")
html = html.replace(anchor, "            </div>\n" + method + '            <div class="space-y-3">', 1)

# --- 5. Блоки «почему» и «наука» в результате -------------------------------
result_block = """
            <div id="result-why" class="hidden bg-cream-100/85 rounded-2xl p-4 sm:p-5 border border-cream-200/70 mb-5">
                <h3 class="text-xs font-bold uppercase tracking-wider text-espresso-700 mb-2">Почему это про тебя</h3>
                <p id="why-text" class="text-sm text-espresso-800 leading-relaxed"></p>
            </div>

            <div id="result-care" class="hidden bg-cream-100/85 rounded-2xl p-4 sm:p-5 border border-cream-200/70 mb-5">
                <h3 class="text-xs font-bold uppercase tracking-wider text-espresso-700 mb-2">Что это значит в быту</h3>
                <ul id="care-list" class="space-y-1.5 text-xs sm:text-[13px] text-espresso-800 leading-relaxed"></ul>
            </div>

            <div id="result-science" class="bg-white/70 rounded-2xl p-4 sm:p-5 border border-cream-200/70 mb-5">
                <h3 class="text-xs font-bold uppercase tracking-wider text-espresso-700 mb-2.5">Что говорит наука</h3>
                <ul id="science-list" class="space-y-2 text-xs sm:text-[13px] text-espresso-800 leading-relaxed"></ul>
                <details class="mt-3 text-[11px] text-espresso-700/80">
                    <summary class="cursor-pointer select-none">Методика и источники</summary>
                    <div class="mt-2 space-y-1.5 leading-relaxed">
                        <p>Шесть шкал и расстояние до профилей пород — авторская модель, вдохновлённая Feline Five и Fe-BARQ. Проценты совпадения показывают близость профилей, а не вероятность.</p>
                        <p>1. Litchfield C.A., Quinton G., Tindle H., Chiera B., Kikillus K.H., Roetman P. (2017). The «Feline Five»: An exploration of personality in pet cats (Felis catus). PLoS ONE 12(8): e0183455.</p>
                        <p>2. Mikkola S., Salonen M., Hakanen E., Sulkama S., Lohi H. (2021). Reliability and Validity of Seven Feline Behavior and Personality Traits. Animals 11(7): 1991.</p>
                        <p>3. Salonen M., Vapalahti K., Tiira K., Mäki-Tanila A., Lohi H. (2019). Breed differences of heritable behaviour traits in cats. Scientific Reports 9: 7949.</p>
                    </div>
                </details>
            </div>
"""
anchor = '            </div>\n\n            <div id="runner-ups-section"'
if anchor not in html:
    raise SystemExit("result anchor not found")
html = html.replace(anchor, "            </div>\n" + result_block + '\n            <div id="runner-ups-section"', 1)

# --- 6. JS: активный профиль пользователя -----------------------------------
html = html.replace("        let activePhotoImage = null;",
                    "        let activeUserVec = null;      // профиль человека по 6 шкалам (после теста)\n        let activePhotoImage = null;", 1)
html = html.replace("            scored.sort((a, b) => a.dist - b.dist);",
                    "            activeUserVec = { ...userVec };\n            scored.sort((a, b) => a.dist - b.dist);", 1)

# --- 7. JS: функции научного блока -----------------------------------------
helpers = """
        // =========================================================================
        // 7a. НАУЧНЫЙ КОММЕНТАРИЙ К РЕЗУЛЬТАТУ
        // =========================================================================
        const TRAIT_LABELS = {
            social: 'социальность', energy: 'энергия', vocal: 'разговорчивость',
            affection: 'тактильность', curiosity: 'любопытство', independence: 'независимость'
        };
        const TRAIT_KEYS = ['social', 'energy', 'vocal', 'affection', 'curiosity', 'independence'];

        function buildWhyYou(breed, userVec) {
            const sorted = [...TRAIT_KEYS].sort((a, b) => breed.traits[b] - breed.traits[a]);
            const top = sorted[0], second = sorted[1], low = sorted[sorted.length - 1];
            let text = `${breed.archetype}: у породы особенно выражены ${TRAIT_LABELS[top]} (${breed.traits[top]}%) и ${TRAIT_LABELS[second]} (${breed.traits[second]}%), а ${TRAIT_LABELS[low]} — наименьшая из шкал (${breed.traits[low]}%).`;
            if (userVec) {
                text += ` По твоим ответам «${TRAIT_LABELS[top]}» — ${userVec[top]}%, «${TRAIT_LABELS[second]}» — ${userVec[second]}%: это точки максимального совпадения. Совпадение считается по всем шести шкалам сразу, поэтому результат не сводится к одной черте.`;
            } else {
                text += ' Совпадение считается по всем шести шкалам сразу, поэтому результат не сводится к одной черте.';
            }
            return text;
        }

        function buildCareTips(breed) {
            const tips = [];
            if (breed.traits.energy >= 70) tips.push('Нужны ежедневные активные игры и пространство для движения: без нагрузки скука быстро переходит в разрушительное поведение.');
            else if (breed.traits.energy <= 35) tips.push('Достаточно коротких спокойных игр: главное — предсказуемый ритм, мягкая лежанка и отсутствие суеты.');
            if (breed.traits.social >= 70) tips.push('Плохо переносит одиночество: важно, чтобы кто-то бывал дома большую часть дня.');
            else if (breed.traits.social <= 40) tips.push('Комфортно при уединении: навязанный контакт и шумные компании скорее вызывают стресс.');
            if (breed.traits.vocal >= 70) tips.push('Будьте готовы к частым и громким «разговорам» — это нормальная часть общения.');
            if (breed.traits.affection >= 70) tips.push('Нужен тактильный контакт: объятия, совместный сон и гладить по настроению.');
            if (breed.traits.curiosity >= 70) tips.push('Нужны новые игрушки, головоломки и вертикальные маршруты — иначе энергия уйдёт в интерьер.');
            if (breed.traits.independence >= 70) tips.push('Важно уважать личные границы: не заставлять сидеть на руках и не тисковать.');
            return tips.slice(0, 3);
        }

        function buildScience(breed, matchPercent) {
            const sorted = [...TRAIT_KEYS].sort((a, b) => breed.traits[b] - breed.traits[a]);
            const items = [];
            if (matchPercent !== null) {
                items.push(`Совпадение ${matchPercent}% — близость твоего профиля к профилю породы по шести шкалам (евклидово расстояние), а не вероятность или «чистота крови».`);
            }
            items.push(`Профиль породы: выше всего ${TRAIT_LABELS[sorted[0]]} (${breed.traits[sorted[0]]}%) и ${TRAIT_LABELS[sorted[1]]} (${breed.traits[sorted[1]]}%), ниже всего ${TRAIT_LABELS[sorted[5]]} (${breed.traits[sorted[5]]}%).`);
            items.push(`Шкалы «социальность к людям», «активность/игривость», «страх» и «агрессия к людям» устойчиво выделяются в опроснике Fe-BARQ; в исследовании 4 316 кошек и 26 групп пород между ними обнаружены статистически значимые межпородные различия (Mikkola et al., 2021).`);
            (BREED_FACTS[breed.id] || []).forEach(f => items.push(f));
            items.push(`Наследуемость поведенческих признаков у кошек оценивается в 0,4–0,53 (Salonen et al., 2019): порода задаёт склонности, но примерно половина различий — среда и опыт. Поэтому портрет вероятностный, а не окончательный.`);
            return items;
        }

"""
anchor = "        // =========================================================================\n        // 8. ЭКСПОРТ PNG"
html = html.replace(anchor, helpers + anchor, 1)

# --- 8. Наполнение блоков в openBreedCard ----------------------------------
old = "            resultDescription.textContent = breed.desc;"
new = """            resultDescription.textContent = breed.desc;
            const whyEl = document.getElementById('why-text');
            const whyBlock = document.getElementById('result-why');
            const sciEl = document.getElementById('science-list');
            if (whyBlock) whyBlock.classList.remove('hidden');
            if (whyEl) whyEl.textContent = buildWhyYou(breed, activeUserVec);
            const careBlock = document.getElementById('result-care');
            const careEl = document.getElementById('care-list');
            if (careBlock) careBlock.classList.remove('hidden');
            if (careEl) careEl.innerHTML = buildCareTips(breed).map(t => `<li class="flex gap-2"><span class="text-terracotta-500 mt-0.5">•</span><span>${t}</span></li>`).join('');
            if (sciEl) {
                sciEl.innerHTML = buildScience(breed, matchPercent).map(t => `<li class="flex gap-2"><span class="text-terracotta-500 mt-0.5">•</span><span>${t}</span></li>`).join('');
            }"""
if old not in html:
    raise SystemExit("description anchor not found")
html = html.replace(old, new, 1)

# --- 9. Сброс профиля при открытии породы из каталога ----------------------
html = html.replace("            activeBreed = breed;\n            activeMatchPercent = matchPercent;",
                    "            activeBreed = breed;\n            activeMatchPercent = matchPercent;\n            if (matchPercent === null) activeUserVec = null;", 1)

# --- 10. Шкалы: добавить ответы пользователя -------------------------------
old_traits = """            traitsContainer.innerHTML = TRAIT_META.map(t => `
                <div>
                    <div class="flex justify-between text-xs font-semibold text-espresso-800 mb-1">
                        <span>${t.label}</span>
                        <span id="val-${t.key}">0%</span>
                    </div>"""
new_traits = """            traitsContainer.innerHTML = TRAIT_META.map(t => `
                <div>
                    <div class="flex justify-between text-xs font-semibold text-espresso-800 mb-1">
                        <span>${t.label}</span>
                        <span id="val-${t.key}">0%</span>
                    </div>
                    ${activeUserVec ? `<div class="text-[11px] text-espresso-700/70 mb-1">твой ответ: ${activeUserVec[t.key]}%</div>` : ''}"""
if old_traits not in html:
    raise SystemExit("traits anchor not found")
html = html.replace(old_traits, new_traits, 1)

old_head = '<h3 class="text-xs font-bold uppercase tracking-wider text-espresso-700 mb-2">Профиль характера</h3>'
new_head = '<h3 class="text-xs font-bold uppercase tracking-wider text-espresso-700 mb-2">Профиль характера: порода и ты</h3>'
html = html.replace(old_head, new_head, 1)


# --- 11. Мелкие правки текста и каталога ------------------------------------
html = html.replace('100% реальные фото котов (TheCatAPI)', 'Реальные фото котов (TheCatAPI и Wikipedia)', 1)
html = html.replace('Вопрос 1 из 10', 'Вопрос 1 из 20', 1)
html = html.replace('style="width: 10%"', 'style="width: 5%"', 1)

old_cat = """                item.className = 'text-left p-2.5 rounded-2xl bg-cream-100/75 hover:bg-cream-200/70 border border-cream-200/80 transition-all cursor-pointer flex items-center gap-3';
                item.innerHTML = `"""
new_cat = """                item.className = 'text-left p-2.5 rounded-2xl bg-cream-100/75 hover:bg-cream-200/70 border border-cream-200/80 transition-all cursor-pointer flex items-center gap-3';
                const ts = [...TRAIT_KEYS].sort((x, y) => b.traits[y] - b.traits[x]);
                const traitLine = `${TRAIT_LABELS[ts[0]]} ${b.traits[ts[0]]}% · ${TRAIT_LABELS[ts[1]]} ${b.traits[ts[1]]}%`;
                item.innerHTML = `"""
assert old_cat in html, "catalog header not found"
html = html.replace(old_cat, new_cat, 1)

old_line = """                        <p class="text-[11px] text-terracotta-600 font-medium truncate mt-0.5">${b.coatLabel} • ${b.origin}</p>"""
new_line = """                        <p class="text-[11px] text-terracotta-600 font-medium truncate mt-0.5">${b.coatLabel} • ${b.origin}</p>
                        <p class="text-[10px] text-espresso-700/60 truncate mt-0.5">${traitLine}</p>"""
assert old_line in html, "catalog line not found"
html = html.replace(old_line, new_line, 1)

html = html.replace('а не вероятность или «чистота крови»', 'а не вероятность и не доля породы', 1)


# --- 12. Перемешивание вопросов и вариантов ответов ------------------------
html = html.replace(
    "        let currentQuestionIndex = 0;\n        let userAnswers = new Array(QUESTIONS.length).fill(null);",
    "        let currentQuestionIndex = 0;\n        let userAnswers = new Array(QUESTIONS.length).fill(null);\n        let sessionQuestions = [];   // вопросы этой попытки в случайном порядке",
    1)

shuffle_js = """        // Перемешивание вопросов и вариантов ответов для каждой новой попытки
        function shuffleArray(arr) {
            const a = [...arr];
            for (let i = a.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [a[i], a[j]] = [a[j], a[i]];
            }
            return a;
        }

        function startNewSession() {
            sessionQuestions = shuffleArray(QUESTIONS.map(q => ({ ...q, options: shuffleArray(q.options) })));
            currentQuestionIndex = 0;
            userAnswers = new Array(sessionQuestions.length).fill(null);
        }

"""
html = html.replace("        function renderQuestion() {", shuffle_js + "        function renderQuestion() {", 1)

html = html.replace("            const q = QUESTIONS[currentQuestionIndex];\n            const total = QUESTIONS.length;",
                    "            const q = sessionQuestions[currentQuestionIndex];\n            const total = sessionQuestions.length;", 1)
html = html.replace("if (currentQuestionIndex < QUESTIONS.length - 1) {",
                    "if (currentQuestionIndex < sessionQuestions.length - 1) {", 1)
html = html.replace("const deltas = QUESTIONS[qIdx].options[optIdx].d;",
                    "const deltas = sessionQuestions[qIdx].options[optIdx].d;", 1)
html = html.replace("""        btnStart.addEventListener('click', () => {
            currentQuestionIndex = 0;
            userAnswers = new Array(QUESTIONS.length).fill(null);
            showScreen(screenQuiz);
            renderQuestion();
        });""",
"""        btnStart.addEventListener('click', () => {
            startNewSession();
            showScreen(screenQuiz);
            renderQuestion();
        });""", 1)
html = html.replace("""        btnRestart.addEventListener('click', () => {
            currentQuestionIndex = 0;
            userAnswers = new Array(QUESTIONS.length).fill(null);
            showScreen(screenStart);
        });""",
"""        btnRestart.addEventListener('click', () => {
            startNewSession();
            showScreen(screenStart);
        });""", 1)


DST.write_text(html, encoding="utf-8")
print("written", DST, len(html), "chars")
