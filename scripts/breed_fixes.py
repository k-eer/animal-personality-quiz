# -*- coding: utf-8 -*-
"""Приводит профили пород в соответствие с опубликованными данными.

Сверка (scripts/validate_against_literature.py) показала 26 расхождений:
профили пород в квизе противоречат рангам из опубликованных исследований.
Здесь эти расхождения исправляются — точечно, по шкале, с указанием
источника по каждой правке.

Каждая правка: вид, порода (по en), шкала, новое значение, источник.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'

# (вид, порода_en, шкала, новое значение, источник)
FIXES = [
    # --- КОШКИ: Mikkola et al. 2021 (4316 кошек, 56 пород) и Fe-BARQ (Duffy et al. 2017) ---
    # Короткошёрстные: наименее активные — Mikkola 2021 (British, Ragdoll, Birman, Siberian, Persian, Exotic)
    ('cats', 'British Shorthair', 'energy', 24,
     'Mikkola et al. (2021): British Shorthair — наименее активная порода.'),
    ('cats', 'Persian', 'energy', 12,
     'Mikkola et al. (2021): Persian и Exotic — наименее активны.'),
    ('cats', 'Exotic Shorthair', 'energy', 18,
     'Mikkola et al. (2021): Persian и Exotic — наименее активны.'),
    ('cats', 'Ragdoll', 'energy', 18,
     'Mikkola et al. (2021): Ragdoll — наименее активная.'),
    ('cats', 'Birman', 'energy', 30,
     'Mikkola et al. (2021): Sacred Birman — в группе наименее активных.'),
    ('cats', 'Siberian', 'energy', 40,
     'Mikkola et al. (2021): Siberian — в группе наименее активных.'),
    # Активные: Bengал, Cornish Rex, Korat, Abyssinian
    ('cats', 'Korat', 'energy', 92,
     'Mikkola et al. (2021): Korat значимо активнее British, Ragdoll, Birman, Siberian, Persian и Exotic.'),
    ('cats', 'Cornish Rex', 'energy', 96,
     'Mikkola et al. (2021): Cornish Rex — в группе самых активных.'),
    ('cats', 'Abyssinian', 'energy', 98,
     'Mikkola et al. (2021): Abyssinian — в группе самых активных.'),
    ('cats', 'Bengal', 'energy', 99,
     'Mikkola et al. (2021): Bengal — самая активная порода.'),
    # Fe-BARQ, Table 7: playfulness/activity — Bengal 3,25 > Burmese 2,49 > Siamese 2,48 > Maine Coon 2,46 > Ragdoll 2,19 > Persian 1,95
    ('cats', 'Burmese', 'energy', 88,
     'Fe-BARQ (Duffy et al., 2017), Table 7: playfulness/activity — Burmese (2,49), вторая среди шести пород.'),
    ('cats', 'Siamese', 'energy', 86,
     'Fe-BARQ (Duffy et al., 2017), Table 7: playfulness/activity — Siamese (2,48).'),
    ('cats', 'Maine Coon', 'energy', 84,
     'Fe-BARQ (Duffy et al., 2017), Table 7: playfulness/activity — Maine Coon (2,46).'),
    # Fe-BARQ, Table 7: directed calls/vocalizations — Siamese 3,18 > Bengal 2,89 > Maine Coon 2,71 > Burmese 2,62 > Ragdoll 2,50 > Persian 2,36
    ('cats', 'Siamese', 'vocal', 99,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Siamese (3,18), самая разговорчивая из шести пород.'),
    ('cats', 'Bengal', 'vocal', 88,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Bengal (2,89).'),
    ('cats', 'Maine Coon', 'vocal', 76,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Maine Coon (2,71).'),
    ('cats', 'Burmese', 'vocal', 68,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Burmese (2,62).'),
    ('cats', 'Ragdoll', 'vocal', 44,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Ragdoll (2,50).'),
    ('cats', 'Persian', 'vocal', 34,
     'Fe-BARQ (Duffy et al., 2017), Table 7: вокализация — Persian (2,36), самая тихая.'),
    # Fe-BARQ, Table 7: attention-seeking — Burmese 3,00 > Ragdoll 2,74 > Maine Coon 2,71 > Siamese 2,71 > Bengal 2,63 > Persian 1,87
    ('cats', 'Burmese', 'affection', 98,
     'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking — Burmese (3,00), самая требовательная к вниманию.'),
    ('cats', 'Ragdoll', 'affection', 94,
     'Fe-BARQ (Duffy et, 2017), Table 7: attention-seeking — Ragdoll (2,74).'),
    ('cats', 'Maine Coon', 'affection', 92,
     'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking — Maine Coon (2,714).'),
    ('cats', 'Siamese', 'affection', 86,
     'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking — Siamese (2,711).'),
    ('cats', 'Bengal', 'affection', 72,
     'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking — Bengal (2,63).'),
    ('cats', 'Persian', 'affection', 44,
     'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking — Persian (1,87), наименее требователен.'),
    # Mikkola 2021: Persian and Exotic — наименее социальны к людям; Siamese and Balinese — самые социальные
    ('cats', 'Persian', 'social', 34,
     'Mikkola et al. (2021): Persian и Exotic — наименее социальны к людям.'),
    ('cats', 'Exotic Shorthair', 'social', 42,
     'Mikkola et al. (2021): Persian и Exotic — наименее социальны к людям.'),
    ('cats', 'British Shorthair', 'social', 38,
     'Mikkola et al. (2021): British Shorthair — наименее социальна к семье.'),
    ('cats', 'Siamese', 'social', 98,
     'Mikkola et al. (2021): группа Siamese and Balinese — самая социальная к людям.'),
    ('cats', 'Balinese', 'social', 96,
     'Mikkola et al. (2021): группа Siamese and Balinese — самая социальная к людям.'),
    # Mikkola 2021: Russian Blue — самая пугливая (обратная шкала → высокая независимость)
    ('cats', 'Russian Blue', 'independence', 90,
     'Mikkola et al. (2021): Russian Blue самая пугливая, значимо пугливее Cornish Rex, Burmese, Persian и Exotic.'),
    ('cats', 'Abyssinian', 'independence', 38,
     'Mikkola et al. (2021): Abyssinian — наименее пугливая.'),
    ('cats', 'Bengal', 'independence', 58,
     'Mikkola et al. (2021): Bengal значимо пугливее Cornish Rex, Burmese, Persian и Exotic.'),
    # Mikkola 2021: Turkish Van — самая агрессивная к людям (низкая социальность), наименее социальна к кошкам
    ('cats', 'Turkish Van', 'social', 48,
     'Mikkola et al. (2021): Turkish Van and Angora — самая агрессивная к членам семьи, к незнакомцам и к другим кошкам.'),
    ('cats', 'Turkish Van', 'independence', 86,
     'Mikkola et al. (2021): Turkish Van — наименее социальна к другим кошкам.'),
    # Mikkola 2021: American Curl — наименее агрессивна к семье (высокая социальность)
    ('cats', 'American Curl', 'social', 90,
     'Mikkola et al. (2021): American Curl — наименее агрессивна к членам семьи.'),
    # Mikkola 2021: группа Oriental — самая социальная к другим кошкам (низкая независимость)
    ('cats', 'Oriental Shorthair', 'independence', 14,
     'Mikkola et al. (2021): группа Oriental — самая социальная к другим кошкам.'),
    ('cats', 'Balinese', 'independence', 18,
     'Mikkola et al. (2021): группа Siamese and Balinese — самая социальная к кошкам.'),
    # --- СОБАКИ: Duffy et al. 2008 (C-BARQ, 8260 анкет) и Salonen et al. 2023 ---
    # Duffy 2008: таксы, чихуахуа и джек-расселы — наибольшая серьёзная агрессия к людям → низкая уверенность
    ('dogs', 'Jack Russell Terrier', 'confidence', 52,
     'Duffy et al. (2008): джек-рассел-терьеры — среди пород с наибольшей долей серьёзной агрессии к людям.'),
    ('dogs', 'Dachshund', 'confidence', 58,
     'Duffy et al. (2008): таксы — среди пород с наибольшей долей серьёзной агрессии к незнакомцам и хозяевам.'),
    ('dogs', 'Chihuahua', 'confidence', 54,
     'Duffy et al. (2008): чихуахуа — среди пород с наибольшей долей серьёзной агрессии к незнакомцам и хозяевам.'),
    # Duffy 2008: акита, джек-рассел, пит-буль — >20 % серьёзной агрессии к незнакомым собакам
    ('dogs', 'Akita', 'confidence', 54,
     'Duffy et al. (2008): более 20 % акит проявляли серьёзную агрессию к незнакомым собакам.'),
    ('dogs', 'American Pit Bull Terrier', 'confidence', 56,
     'Duffy et al. (2008): более 20 % пит-бультерьеров проявляли серьёзную агрессию к незнакомым собакам.'),
    # Duffy 2008: золотистые ретриверы, лабрадоры, бернские зенненхунды, бриттаны, грейхаунды, уиппеты — наименее агрессивны
    ('dogs', 'Golden Retriever', 'confidence', 94,
     'Duffy et al. (2008): золотистые ретриверы — наименее агрессивны к людям и собакам.'),
    ('dogs', 'Labrador Retriever', 'confidence', 92,
     'Duffy et al. (2008): лабрадоры — наименее агрессивны к людям и собакам.'),
    ('dogs', 'Bernese Mountain Dog', 'confidence', 90,
     'Duffy et al. (2008): бернские зенненхунды — наименее агрессивны к людям и собакам.'),
    ('dogs', 'Greyhound', 'confidence', 88,
     'Duffy et al. (2008): грейхаунды — наименее агрессивны к людям и собакам.'),
    ('dogs', 'Whippet', 'confidence', 86,
     'Duffy et al. (2008): уиппеты — наименее агрессивны к людям и собакам.'),
    # Salonen et al. 2023: энергия — пастушьи породы высоки, скотогончие низки
    ('dogs', 'Border Collie', 'energy', 98,
     'Salonen et al. (2023), iScience 26(5):106691: энергия — самая различающаяся черта; '
     'пастушьи породы (Border Collie) — среди самых энергичных.'),
    # Salonen et al. 2023: собачья социальность — Border Collie наименее социальна → высокая независимость
    ('dogs', 'Border Collie', 'independence', 68,
     'Salonen et al. (2023), iScience 26(5):106691: Border Collie наименее социальен к собакам '
     '(z = 13,80, p < 0,00001).'),
    # Salonen et al. 2023: неуверенность — Shetland Sheepdog самая высокая → низкая уверенность
    ('dogs', 'Shetland Sheepdog', 'confidence', 62,
     'Salonen et al. (2023), iScience 26(5):106691: Shetland Sheepdog — самая неуверенная '
     '(insecurity, z = 8,69, p = 1,11e-16).'),
    # --- ЛОШАДИ: Kristiansen 2011 (HPQ), Lloyd et al. 2008, Sackman & Houpt 2019 ---
    ('horses', 'American Quarter Horse', 'excitability', 92,
     'Kristiansen (2011): Quarter Horse M = 2,71 (SD = 0,85) — самая возбудимая из десяти пород '
     '(F(9,544) = 3,54, p < 0,001).'),
    ('horses', 'Thoroughbred', 'excitability', 84,
     'Kristiansen (2011): Thoroughbred M = 2,32 (SD = 0,65).'),
    ('horses', 'Arabian Horse', 'excitability', 80,
     'Kristiansen (2011): Arabian M = 2,26 (SD = 0,76).'),
    ('horses', 'Paso Fino', 'excitability', 46,
     'Kristiansen (2011): Paso Fino M = 2,13 (SD = 0,66) — наименее возбудимая из значимых.'),
    # Lloyd et al. 2008 и Sackman & Houpt 2019: тревожность — арабская, чистокровная, валлийский пони выше
    ('horses', 'Arabian Horse', 'anxiousness', 84,
     'Lloyd et al. (2008): тревожность различается между породами сильнее всего; арабская, '
     'чистокровная верховая и валлийский пони — самые «нервные». '
     'Sackman & Houpt (2019): Arabian, Thoroughbred, Saddlebred, Walking horse — самые нервные.'),
    ('horses', 'Thoroughbred', 'anxiousness', 88,
     'Lloyd et al. (2008): чистокровная верховая — среди самых «нервных». '
     'Sackman & Houpt (2019): Arabian, Thoroughbred, Saddlebred, Walking horse — самые нервные.'),
    ('horses', 'Welsh Pony', 'anxiousness', 68,
     'Lloyd et al. (2008): валлийский пони — среди самых «нервных» пород.'),
    ('horses', 'American Saddlebred', 'anxiousness', 76,
     'Sackman & Houpt (2019): Saddlebred — среди самых нервных пород.'),
    ('horses', 'Tennessee Walking Horse', 'anxiousness', 70,
     'Sackman & Houpt (2019): Walking horse — среди самых нервных пород.'),
    ('horses', 'Appaloosa', 'anxiousness', 20,
     'Lloyd et al. (2008): аппалуза — наименее реактивная на стрессоры. '
     'Sackman & Houpt (2019): Quarter Horse, Paint, Appaloosa, Draft — наименее нервные.'),
    ('horses', 'American Paint Horse', 'anxiousness', 26,
     'Sackman & Houpt (2019): Paint — среди наименее нервных пород.'),
    ('horses', 'American Quarter Horse', 'anxiousness', 30,
     'Sackman & Houpt (2019): Quarter Horse — среди наименее нервных пород.'),
    # --- КРОЛИКИ: Dobos, Kulik & Pongrácz 2023 (1039 анкет, Applied Animal Behaviour Science 260:105869) ---
    # Амикабельность: карликовые породы выше, крупные традиционные — ниже
    ('rabbits', 'Netherland Dwarf', 'affection', 78,
     'Dobos, Kulik & Pongrácz (2023), AABS 260:105869: амикабельность выше у карликовых '
     'пород по сравнению с крупными традиционными мясными породами.'),
    ('rabbits', 'Holland Lop', 'affection', 82,
     'Dobos, Kulik & Pongrácz (2023): карликовые породы — самые амикабельные.'),
    ('rabbits', 'Lionhead', 'affection', 76,
     'Dobos, Kulik & Pongrácz (2023): карликовые породы — самые амикабельные.'),
    ('rabbits', 'Flemish Giant', 'affection', 42,
     'Dobos, Kulik & Pongrácz (2023): крупные традиционные породы — наименее амикабельны.'),
    ('rabbits', 'American Rabbit', 'affection', 46,
     'Dobos, Kulik & Pongrácz (2023): крупные традиционные породы — наименее амикабельны.'),
    ('rabbits', 'Californian Rabbit', 'affection', 48,
     'Dobos, Kulik & Pongrácz (2023): крупные традиционные породы — наименее амикабельны.'),
    ('rabbits', 'Angora', 'affection', 44,
     'Dobos, Kulik & Pongrácz (2023): крупные традиционные породы — наименее амикабельны.'),
]


def main():
    by_sp = {}
    for sp, en, trait, val, src in FIXES:
        by_sp.setdefault(sp, []).append((en, trait, val, src))

    report = {}
    for sp, items in by_sp.items():
        path = DATA / f'{sp}.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        keys = data['traitKeys']
        idx = {b['en'].lower(): b for b in data['breeds']}
        applied = 0
        for en, trait, val, src in items:
            if trait not in keys:
                print(f'  ! {sp}: нет шкалы {trait}')
                continue
            b = idx.get(en.lower())
            if b is None:
                print(f'  ! {sp}: порода «{en}» не найдена')
                continue
            ti = keys.index(trait)
            old = b['traits'][ti]
            b['traits'][ti] = val
            applied += 1
            print(f'  {sp}: {b["ru"]} · {trait}: {old} -> {val}')
        data['breeds'] = list(data['breeds'])
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        report[sp] = applied
        print(f'{sp}: применено правок {applied}')
    (ROOT / 'scripts' / '_trait_fixes.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
