# -*- coding: utf-8 -*-
"""Ручная куратура каталога попугаев.

DROP — записи, которые убираем: обзорные страницы и виды вне списка.
RENAME — точные русские названия для известных видов.
GROUP_FIX — уточнение группы (small / medium / large).
NOTES — ручные заметки для видов без русской статьи.
"""

DROP = {
    'List of parrots': 'страница-список, не вид',
    'Parrots': 'обзорная статья, не вид',
}

RENAME = {
    'Budgerigar': 'Волнистый попугай',
    'Cockatiel': 'Корелла',
    'African Grey Parrot': 'Жако',
    'Blue-and-yellow Macaw': 'Сине-жёлтый ара',
    'Sun Conure': 'Солнечная аратинга',
    'Green-cheeked Conure': 'Зеленощёкая аратинга',
    'Rose-ringed Parakeet': 'Ожереловый попугай Крамера',
    'Umbrella Cockatoo': 'Белый какаду',
    'Blue-fronted Amazon': 'Синелобый амазон',
    'Lovebird': 'Неразлучник',
    'Monk Parakeet': 'Монашеский попугай',
    'Eclectus Parrot': 'Электус',
    'Blue-headed Pionus': 'Синеголовый пионус',
    'Alexandrine Parakeet': 'Александровский попугай',
    "Bourke's Parrot": 'Попугай Бурка',
    'Caique': 'Каик',
    'Galah': 'Галла',
    'Green-winged Macaw': 'Зелёно-красный ара',
    "Hahn's Macaw": 'Карликовый ара',
    'Kakariki': 'Какарики',
    'Lorikeet': 'Лори',
    'Parrotlet': 'Воробьиный попугай',
    'Rosella': 'Розелла',
    'Senegal Parrot': 'Сенегальский попугай',
    'Yellow-naped Amazon': 'Желтоносый амазон',
    'Red-tailed Black Cockatoo': 'Краснохвостый чёрный какаду',
    "Major Mitchell's Cockatoo": 'Какаду Митчелла',
    'Blue-crowned Conure': 'Синехохлая аратинга',
    'Nanday Conure': 'Черношапочная аратинга',
    'Patagonian Conure': 'Патагонская аратинга',
    'Red-fronted Parrot': 'Краснолобый попугай',
    'Red-rumped Parrot': 'Краснохвостый попугай',
    'Golden-shouldered Parrot': 'Золотоплечий попугай',
    'Red-browed Parrot': 'Краснобровый попугай',
    'Yellow-tailed Black Cockatoo': 'Желтохвостый чёрный какаду',
    'Gang-gang Parrot': 'Ганг-ганг',
    'Bronzy-winged Parrot': 'Бронзовокрылый попугай',
    'Ground Parrot': 'Наземный попугай',
    'Night Parrot': 'Ночной попугай',
    'Rock Parrot': 'Скальный попугай',
    'Swift Parrot': 'Попугай-стриж',
    'Orange-bellied Parrot': 'Оранжевобрюхий попугай',
    'Blue-winged Parrot': 'Синекрылый попугай',
    'Red-rumped Parrot': 'Краснозадний попугай',
    'Turquoise Parrot': 'Бирюзовый попугай',
    'Scarlet-chested Parrot': 'Алогрудый попугай',
    'Red-cheeked Parrot': 'Краснощёкий попугай',
    'Green-cheeked Parrot': 'Зеленощёкий попугай',
    'Brown-backed Parrotlet': 'Коричнеспинный воробьиный попугай',
    'Dusky-headed Parakeet': 'Тёмноголовый попугай',
    'Golden-winged Parakeet': 'Золотокрылый попугай',
    'Plum-headed Parakeet': 'Сливовоголовый попугай',
    'Slaty-headed Parakeet': 'Сероголовый попугай',
    "Layard's Parakeet": 'Попугай Лайярда',
    'Derbyan Parakeet': 'Дербианский попугай',
    'Brotogeris Parakeet': 'Бротегерис',
    'Grey-cheeked Parakeet': 'Серощёкий попугай',
    'Malabar Parakeet': 'Малабарский попугай',
    'Nicobar Parakeet': 'Никобарский попугай',
    'Fischer\'s Lovebird': 'Неразлучник Фишера',
    'Yellow-collared Lovebird': 'Желтошейковый неразлучник',
    'Black-cheeked Lovebird': 'Чернощёкий неразлучник',
    'Rosy-faced Lovebird': 'Розоволицый неразлучник',
    'Black-collared Lovebird': 'Черношейковый неразлучник',
    'Lilian\'s Lovebird': 'Неразлучник Лилиан',
    'Red-headed Lovebird': 'Красноголовый неразлучник',
    'Vasa Parrot': 'Ваза',
    'Black Vulture': 'Чёрный стервятник',
}

ALIASES = {
    'Grey parrot': 'African Grey Parrot',
    'White cockatoo': 'Umbrella Cockatoo',
    'African grey parrot': 'African Grey Parrot',
    'Umbrella cockatoo': 'Umbrella Cockatoo',
}

GROUP_FIX = {
    'Kākāpō': 'large',
    'Kakapo': 'large',
    'Kea': 'large',
    'Kākā': 'large',
    'Kaka': 'large',
    'Nestor notabilis': 'large',
}

NOTES = {
}