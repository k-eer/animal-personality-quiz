# -*- coding: utf-8 -*-
"""Ручная куратура каталога кошек.

DROP — записи, которые убираем: дубли одного вида/породы под разными
названиями и «породы» из рекламных источников, которых нет в Википедии.
RENAME — корректные русские названия (транслитерация даёт мусор).
GROUP_FIX — уточнение группы шерсти.
"""

# --- убираем: дубли и несуществующие/рекламные «породы» -----------------
DROP = {
    'African cheetah': 'дубль «Гепард» (Cheetah)',
    'Clouded tiger cat': 'дубль «Дымчатый леопард»',
    'Mexican bobcat': 'дубль «Рыжая рысь»',
    'Wildcat': 'дубль «Европейская дикая кошка»',
    'Colourpoint': 'дубль «Колорпойнт короткошёрстный»',
    'Genetta': 'генетта — это циветта, не кошка',
    'Elf': 'рекламная «порода», дублирует «Кот-эльф»',
    'Caraval': 'рекламный гибрид',
    'Cashmere cat': 'дубль «Бенгальская»',
    'Pantherette': 'рекламная «порода»',
    'Alpine Lynx': 'рекламная «порода»',
    'American Lynx': 'рекламная «порода»',
    'Congolese spotted lion': 'не существует',
    'Caucasian black cat': 'рекламная «порода»',
    'Pittsburgh refrigerator cat': 'старое название американской короткошёрстной',
    'Aphrodite': 'дубль «Кипрская кошка (Афродита)»',
    "Aphrodite's Giant": 'дубль «Кипрская кошка (Афродита)»',
    'Van cat': 'дубль «Турецкий ван»',
    'Russian White, Russian Black and Russian Tortoiseshell': 'дубль «Русская белая»',
    'Safari': 'рекламная «порода»',
    'Safari cat': 'рекламная «порода»',
    'Tasman Manx': 'разновидность мэнкса, отдельной породой не значится',
    'Tasman Manx cat': 'разновидность мэнкса, отдельной породой не значится',
}

# --- правильные русские названия ----------------------------------------
RENAME = {
    'Scottish Shorthair': 'Шотландская короткошёрстная',
    'Cyprus': 'Кипрская кошка (Афродита)',
    'Korn Ja or Konja': 'Корн-Джа',
    'African wildcat': 'Африканская дикая кошка',
    'Chinese mountain cat': 'Китайская горная кошка',
    'Leopard cat': 'Дикая бенгальская кошка',
    'Amur cat': 'Амурская кошка',
    'Amur leopard cat': 'Амурский леопардовый кот',
    'Bornean clouded leopard': 'Борнейский дымчатый леопард',
    'Formosan clouded leopard': 'Тайваньский дымчатый леопард',
    'Sumatran clouded leopard': 'Суматринский дымчатый леопард',
    "Garlepp's pampas cat": 'Кошка Гарлеппа',
    'Gulf Coast jaguarundi': 'Прибрежная ягуарунди',
    'Iriomote cat': 'Ириомотская кошка',
    'Pantanal cat': 'Пантанальская кошка',
    'Visayan leopard cat': 'Висаянский леопардовый кот',
}

# --- уточнение группы шерсти --------------------------------------------
GROUP_FIX = {
    'Domestic cat': 'short',
    'Tasman Manx': 'short',
    'LaPerm longhair': 'long',
    'LaPerm shorthair': 'short',
    'Selkirk Rex longhair': 'long',
    'Pixie-bob longhair': 'long',
    'Scottish Fold longhair': 'long',
    'Burmese Longhair': 'long',
    'Asian Semi-longhair': 'long',
}

COAT_WORD = {
    'short': 'короткой',
    'long': 'длинной',
    'hairless': 'бесшёрстной',
    'curly': 'кудрявой',
}


# --- ручные заметки для отдельных записей --------------------------------
NOTES = {
    'Isle of Man Longhair cat':
        'Длинношёрстная разновидность мэнкса: та же бесхвостая порода, '
        'но с удлинённой шерстью и кисточкой на хвосте',
    'Isle of Man Shorthair cat':
        'Короткошёрстная разновидность мэнкса: гладкая плотная шерсть '
        'и полностью или частично отсутствующий хвост',
}
