# -*- coding: utf-8 -*-
"""Ручная куратура каталога лошадей.

DROP — записи, которые убираем: дубли одного вида под разными названиями,
обзорные статьи и страницы-списки (не породы).
RENAME — корректные русские названия.
GROUP_FIX — уточнение группы (riding / draft / pony).
NOTES — ручные заметки для пород без русской статьи.
"""

DROP = {
    'Brillant 755': 'марка, а не порода',
    'List of horse breeds in DAD-IS': 'страница-список, не порода',
    'Extinct native Japanese horse breeds': 'обзорная статья, не порода',
    'History of horse domestication theories': 'обзорная статья, не порода',
    'Comtois': 'дубль «Comtois horse»',
    'Breton bidet': 'дубль «Breton horse»',
    'Belgian Draught': 'дубль «Belgian Draft»',
    'Cuban Criollo horse': 'дубль «Cuban Criollo»',
    'Kaimanawa horse': 'дубль «Kaimanawa horses»',
    'Kustanai horse': 'дубль «Kustanair»',
    'Sumbawa Pony': 'дубль «Sumba and Sumbawa Pony»',
    'Lac La Croix Pony': 'дубль «Lac La Croix Indian Pony»',
    'Dülmener': 'дубль «Dülmen Pony»',
    'Groninger': 'дубль «Groningen Horse»',
    'Gelderlander': 'дубль «Gelderland horse»',
    'Unmol': 'дубль «Unmol Horse»',
    'Sarcidano': 'дубль «Sarcidano horse»',
    'Miyako horse': 'дубль «Miyako Pony»',
    'Retuertas': 'дубль «Retuerta horse»',
    'Guoxia': 'дубль «Chinese Guoxia»',
    'Sable Island horse': 'дубль «Sable Island Pony»',
    "Przewalski's horse": 'дикий вид, а не порода',
}

RENAME = {
    'Pony of the Americas': 'Пони Америки',
    'Friesian Sporthorse': 'Фризский спортхорс',
    'North American Sportpony': 'Североамериканский спортпони',
    'French Anglo-Arab': 'Французский англо-араб',
    'Part-Arabian': 'Полуарабская порода',
    'Criollo horse': 'Криолло',
    'Spanish Jennet Horse': 'Испанский женет',
    'Mountain Pleasure Horse': 'Американская горная лошадь',
    'North American Single-footing Horse': 'Североамериканская синглфутовая лошадь',
    'Kaimanawa horses': 'Каиманава',
    'Czechoslovakian Small Riding Pony': 'Чехословацкое верховое пони',
    'Dülmen Pony': 'Дюльменское пони',
    'Nordlandshest/ Lyngshest': 'Нордландсхест и лингсхест',
    'Ostfriesen and Alt-Oldenburger': 'Остфризен и альт-ольденбургер',
    'Sandalwood Pony': 'Сандаловское пони',
    'Hackney pony': 'Хакнэ-пони',
    'Haguard': 'Хагуард (французская цыганская)',
    'Przewalski horse': 'Лошадь Пржевальского',
}

GROUP_FIX = {
    'American Miniature Horse': 'pony',
    'Dutch Miniature': 'pony',
    'Miniature horse': 'pony',
    'Nivernais horse': 'draft',
    'Poitevin horse': 'draft',
    'Postier Breton': 'draft',
    'Belgian Trotter': 'riding',
    'Standardbred': 'riding',
    'Orlov Trotter': 'riding',
    'Russian Trotter': 'riding',
    'Dutch Harness Horse': 'riding',
    'North Swedish horse': 'riding',
    'Siciliano indigeno': 'riding',
    'Sanfratellano': 'riding',
    'Maresmano': 'riding',
    'Maremmano': 'riding',
}

NOTES = {
}