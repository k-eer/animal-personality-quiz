# -*- coding: utf-8 -*-
"""Единый источник опубликованных опорных значений.

Содержит ТОЛЬКО то, что реально прочитано в открытых источниках.

ФОРМАТ ЗАПИСИ шкалы — словарь:
    'label'   — подпись источника (цитата);
    'values'  — {порода: опубликованное число} для числового источника:
                 задаёт ПОЛНЫЙ порядок (равные числа порядка не задают);
    'groups'  — список групп для рангового источника: каждая группа
                 выше следующей, внутри группы порядок не задан;
    'reverse' — True, если шкала квиза ОБРАТНА публикации
                 (уверенность обратна агрессии).

Порядок всегда задаётся В ШКАЛЕ КВИЗА: build_entries возвращает пары
(a выше b) уже с учётом reverse.

ИСТОЧНИКИ

Fe-BARQ (Duffy, Diniz de Moura & Serpell 2017, Behavioural Processes
141:329-341, Table 7) — средние по шести породам (Bengal, Burmese, Maine
Coon, Persian, Ragdoll, Siamese) по факторам playfulness/activity, directed
vocalization, attention-seeking, sociability.

Duffy, Hsu & Serpell (2008), Applied Animal Behaviour Science
114(3-4):441-460, Tables 3-4 — доля собак с серьёзной агрессией к
незнакомым собакам.

Mikkola et al. (2021), Animals 11(7):1991 — текстовые экстремумы: к
кошкам Oriental самая социальная, Turkish Van самая несоциальная; к людям
Siamese и Balinese самые социальные, Persian и Exotic наименее; активность
Bengal самая высокая, Persian и Exotic наименьшая.

Kristiansen (2011) — средние по Excitability: Quarter Horse 2,71;
Thoroughbred 2,32; Arabian 2,26; Paso Fino 2,13. Sackman & Houpt (2019):
Arabian, Thoroughbred, Saddlebred и Walking horse самые нервные; Quarter
Horse, Paint, Appaloosa и Draft наименее нервные.

Dobos, Kulik & Pongrácz (2023), AABS 260:105869 — амикабельность выше у
карликовых пород, чем у крупных традиционных мясных.

Grant et al. (2024), AABS 279:106387 — 8 таксономических групп; африканские
серые жако менее уверенные, чем все группы кроме волнистых; конуры и
неразлучники самые игривые; Poicephalus самые нервозные и наименее игривые.
Coutant et al. (2018), AABS 202:100-111 — амазонские попугаи неофобичнее и
тревожнее африканских серых жако.
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

FEBARQ = {
    'energy': {
        'label': 'Fe-BARQ (Duffy et al., 2017), Table 7: playfulness/activity',
        'values': {
            'Bengal': 3.25, 'Burmese': 2.49, 'Siamese': 2.48,
            'Maine Coon': 2.46, 'Ragdoll': 2.19, 'Persian': 1.95,
        },
    },
    'vocal': {
        'label': 'Fe-BARQ (Duffy et al., 2017), Table 7: directed vocalization',
        'values': {
            'Siamese': 3.18, 'Bengal': 2.89, 'Maine Coon': 2.71,
            'Burmese': 2.62, 'Ragdoll': 2.50, 'Persian': 2.36,
        },
    },
    'affection': {
        'label': 'Fe-BARQ (Duffy et al., 2017), Table 7: attention-seeking',
        'values': {
            'Burmese': 3.00, 'Ragdoll': 2.74, 'Maine Coon': 2.714,
            'Siamese': 2.711, 'Bengal': 2.63, 'Persian': 1.87,
        },
    },
    'social': {
        'label': 'Fe-BARQ (Duffy et al., 2017), Table 7: sociability',
        'values': {
            'Burmese': 3.03, 'Siamese': 2.68, 'Bengal': 2.56,
            'Maine Coon': 2.26, 'Ragdoll': 2.08, 'Persian': 2.04,
        },
    },
}

DUFFY2008 = {
    'confidence': {
        'label': 'Duffy et al. (2008), Tables 3-4: серьёзная агрессия к '
                 'незнакомым собакам (обратная шкала)',
        'reverse': True,
        'values': {
            'American Pit Bull Terrier': 22.0, 'Jack Russell Terrier': 21.8,
            'Australian Cattle Dog': 20.6, 'Dachshund': 17.6, 'Chihuahua': 17.9,
            'Soft Coated Wheaten Terrier': 16.2, 'English Springer Spaniel': 17.5,
            'German Shepherd': 16.4, 'Australian Shepherd': 14.7,
            'Border Collie': 13.5, 'Doberman Pinscher': 11.1, 'Boxer': 15.7,
            'Airedale Terrier': 9.1, 'Cocker Spaniel (American)': 8.0,
            'Great Dane': 8.0, 'Yorkshire Terrier': 5.56, 'Poodle': 7.7,
            'Rottweiler': 7.6, 'Golden Retriever': 7.2, 'Shetland Sheepdog': 3.5,
            'Whippet': 3.4, 'Bernese Mountain Dog': 4.5, 'Brittany Spaniel': 4.5,
            'Bichon Frise': 4.6, 'Beagle': 6.0, 'Labrador Retriever': 4.3,
            'Havanese': 5.7, 'Portuguese Water Dog': 5.7, 'Greyhound': 1.6,
            'Rhodesian Ridgeback': 4.4, 'Siberian Husky': 5.6,
            'Mastiff (English)': 6.3, 'Collie': 7.0, 'Akita': 29.3,
            'Basset Hound': 1.99, 'West Highland White Terrier': 1.09,
        },
    },
}

MIKKOLA = {
    'independence': {
        'label': 'Mikkola et al. (2021): социализация к кошкам — Turkish Van '
                 'наименее социальная, Oriental наиболее социальная '
                 '(обратная шкала независимости)',
        'groups': [
            ['Turkish Van'],
            ['Oriental Shorthair'],
        ],
    },
}

HORSES = {
    'excitability': {
        'label': 'Kristiansen (2011): средние по Excitability',
        'values': {
            'American Quarter Horse': 2.71, 'Thoroughbred': 2.32,
            'Arabian Horse': 2.26, 'Paso Fino': 2.13,
        },
    },
    'anxiousness': {
        'label': 'Sackman & Houpt (2019) + Lloyd et al. (2008): тревожность',
        'groups': [
            ['Arabian Horse', 'Thoroughbred', 'American Saddlebred',
             'Tennessee Walking Horse', 'Welsh Pony'],
            ['American Quarter Horse', 'American Paint Horse', 'Appaloosa'],
        ],
    },
}

RABBITS = {
    'affection': {
        'label': 'Dobos, Kulik & Pongrácz (2023): амикабельность',
        'groups': [
            ['Holland Lop', 'Netherland Dwarf', 'Lionhead', 'Mini Rex'],
            ['American Rabbit', 'Californian Rabbit', 'Flemish Giant'],
        ],
    },
}

PARROTS = {
    'confidence': {
        'label': 'Coutant et al. (2018) + Grant et al. (2024): уверенность',
        'groups': [
            ['Blue-fronted Amazon', 'Yellow-naped Amazon', 'Blue-and-yellow Macaw',
             'Umbrella Cockatoo'],
            ['African Grey Parrot'],
        ],
    },
    'playfulness': {
        'label': 'Grant et al. (2024): конуры и неразлучники самые игривые',
        'groups': [
            ['Sun Conure', 'Green-cheeked Conure', 'Budgerigar'],
            ['Cockatiel', 'Umbrella Cockatoo', 'African Grey Parrot'],
        ],
    },
}

REFERENCES = {
    'cats': {**FEBARQ, **MIKKOLA},
    'dogs': {**DUFFY2008},
    'horses': HORSES,
    'rabbits': RABBITS,
    'parrots': PARROTS,
}

ALIASES = {
    'American Pit Bull Terrier': ['American Pit Bull Terrier', 'Pit Bull', 'Pit Bull Terrier'],
    'Shetland Sheepdog': ['Shetland Sheepdog', 'Sheltie'],
    'Cocker Spaniel (American)': ['American Cocker Spaniel', 'Cocker Spaniel'],
    'English Springer Spaniel': ['English Springer Spaniel', 'Springer Spaniel'],
    'Collie': ['Rough Collie', 'Smooth Collie', 'Collie'],
    'Australian Cattle Dog': ['Australian Cattle Dog', 'Blue Heeler'],
    'Mastiff (English)': ['Mastiff (English)', 'English Mastiff', 'Mastiff'],
    'Brittany Spaniel': ['Brittany Spaniel', 'Brittany'],
    'Soft Coated Wheaten Terrier': ['Soft Coated Wheaten Terrier', 'Wheaten Terrier'],
    'Doberman Pinscher': ['Doberman Pinscher', 'Doberman'],
    'Portuguese Water Dog': ['Portuguese Water Dog'],
    'Yorkshire Terrier': ['Yorkshire Terrier', 'Yorkshire'],
    'Bichon Frise': ['Bichon Frise', 'Bichon'],
    'Havanese': ['Havanese'],
    'Airedale Terrier': ['Airedale Terrier'],
    'Great Dane': ['Great Dane'],
    'Boxer': ['Boxer'],
    'Beagle': ['Beagle'],
    'Rhodesian Ridgeback': ['Rhodesian Ridgeback'],
    'Siberian Husky': ['Siberian Husky', 'Husky'],
    'Akita': ['Akita', 'Akita Inu', 'American Akita'],
    'Chihuahua': ['Chihuahua'],
    'Dachshund': ['Dachshund'],
    'Jack Russell Terrier': ['Jack Russell Terrier', 'Jack Russell'],
    'Border Collie': ['Border Collie'],
    'Australian Shepherd': ['Australian Shepherd'],
    'German Shepherd': ['German Shepherd', 'German Shepherd Dog'],
    'Rottweiler': ['Rottweiler'],
    'Greyhound': ['Greyhound'],
    'Whippet': ['Whippet'],
    'Golden Retriever': ['Golden Retriever'],
    'Labrador Retriever': ['Labrador Retriever', 'Labrador'],
    'Bernese Mountain Dog': ['Bernese Mountain Dog', 'Bernese Mountain'],
    'Birman': ['Birman', 'Sacred Birman'],
    'Oriental Shorthair': ['Oriental Shorthair', 'Oriental'],
    'Turkish Van': ['Turkish Van', 'Van Cat'],
    'Maine Coon': ['Maine Coon'],
    'American Quarter Horse': ['American Quarter Horse', 'Quarter Horse'],
    'Thoroughbred': ['Thoroughbred'],
    'Arabian Horse': ['Arabian Horse', 'Arabian'],
    'Paso Fino': ['Paso Fino'],
    'American Saddlebred': ['American Saddlebred', 'Saddlebred'],
    'Tennessee Walking Horse': ['Tennessee Walking Horse', 'Walking Horse'],
    'American Paint Horse': ['American Paint Horse', 'Paint Horse'],
    'Appaloosa': ['Appaloosa'],
    'Welsh Pony': ['Welsh Pony'],
    'Holland Lop': ['Holland Lop'],
    'Netherland Dwarf': ['Netherland Dwarf'],
    'Lionhead': ['Lionhead'],
    'Mini Rex': ['Mini Rex', 'Mini-Rex'],
    'American Rabbit': ['American Rabbit', 'American'],
    'Californian Rabbit': ['Californian Rabbit', 'Californian'],
    'Flemish Giant': ['Flemish Giant', 'Flemish'],
    'Blue-fronted Amazon': ['Blue-fronted Amazon', 'Blue-fronted Amazon Parrot'],
    'Yellow-naped Amazon': ['Yellow-naped Amazon', 'Yellow-naped Amazon Parrot'],
    'Blue-and-yellow Macaw': ['Blue-and-yellow Macaw', 'Blue-and-yellow Macaw Parrot'],
    'Umbrella Cockatoo': ['Umbrella Cockatoo', 'White Cockatoo'],
    'African Grey Parrot': ['African Grey Parrot', 'African Grey', 'Gray Parrot'],
    'Sun Conure': ['Sun Conure', 'Sun Parakeet'],
    'Green-cheeked Conure': ['Green-cheeked Conure', 'Green-cheeked Parakeet'],
    'Budgerigar': ['Budgerigar', 'Budgie'],
    'Cockatiel': ['Cockatiel'],
}


def resolve(breeds, name):
    """Находит породу в данных по имени из публикации."""
    for cand in ALIASES.get(name, [name]):
        exact = [b for b in breeds if b['en'].lower() == cand.lower()]
        if exact:
            return exact[0]
    for cand in ALIASES.get(name, [name]):
        part = [b for b in breeds if cand.lower() in b['en'].lower()]
        if len(part) == 1:
            return part[0]
    return None


def build_entries(sp, breeds, trait_keys):
    """Строит проверяемые записи по шкалам вида.

    Возвращает для 'numeric' поле 'order' — породы в порядке УБЫВАНИЯ
    значения шкалы квиза (с учётом reverse), и 'pairs' — пары
    (a выше b).
    """
    out = []
    for trait, spec in REFERENCES.get(sp, {}).items():
        if trait not in trait_keys:
            continue
        label = spec['label']
        if 'groups' in spec:
            groups = []
            missing = []
            for g in spec['groups']:
                names = []
                for name in g:
                    b = resolve(breeds, name)
                    if b is None:
                        missing.append(name)
                    else:
                        names.append(b['ru'])
                if names:
                    groups.append(names)
            if len(groups) < 2:
                continue
            pairs = []
            for i in range(len(groups)):
                for j in range(i + 1, len(groups)):
                    for a in groups[i]:
                        for b2 in groups[j]:
                            pairs.append((a, b2))
            out.append({'species': sp, 'trait': trait, 'label': label,
                        'mode': 'groups', 'groups': groups, 'pairs': pairs,
                        'missing': missing})
        else:
            values = spec.get('values', {})
            reverse = spec.get('reverse', False)
            rows = []
            missing = []
            for name, v in values.items():
                b = resolve(breeds, name)
                if b is None:
                    missing.append(name)
                else:
                    rows.append({'name': name, 'pub': v, 'ru': b['ru']})
            if len(rows) < 2:
                continue
            # в шкале квиза: выше = лучше. reverse -> инвертируем published.
            rows.sort(key=lambda x: (x['pub'] if reverse else -x['pub']))
            pairs = []
            for i in range(len(rows)):
                for j in range(i + 1, len(rows)):
                    if rows[i]['pub'] != rows[j]['pub']:
                        pairs.append((rows[i]['ru'], rows[j]['ru']))
            out.append({'species': sp, 'trait': trait, 'label': label,
                        'mode': 'numeric', 'reverse': reverse,
                        'rows': rows, 'pairs': pairs, 'missing': missing})
    return out
