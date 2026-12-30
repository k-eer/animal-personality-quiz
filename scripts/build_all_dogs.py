#!/usr/bin/env python3
"""Собирает полный каталог собак из списка пород Википедии (559 записей).

Источники:
  /tmp/en_breeds.json     — список породы/типы с en.wikipedia.org/wiki/List_of_dog_breeds
  /tmp/ru_fci_rows.json   — таблица FCI с русскими названиями, группой и страной
  src/.../dogs.json       — уже написанные вручную 60 пород (сохраняются)

Русские названия: сначала совпадение с FCI по английскому или русскому имени,
затем пословный перевод, затем транслитерация. Профили — оценки по группе FCI
с детерминированной вариацией; это ориентир, а не измерение.
"""
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'src' / 'animal-quiz' / 'data'
DOGS_PATH = DATA / 'dogs.json'
BASE_PATH = DATA / 'dogs_base.json'

EN = json.load(open(DATA / 'en_dog_breeds.json', encoding='utf-8'))
FCI = json.load(open(DATA / 'ru_fci_rows.json', encoding='utf-8'))
OLD = json.loads(BASE_PATH.read_text(encoding='utf-8'))
EXISTING = OLD['breeds']

ADJ = {
    'afghan': 'афганский', 'african': 'африканский', 'alaskan': 'аляскинский',
    'american': 'американский', 'anatolian': 'анатолийский', 'andalusian': 'андалузский',
    'appenzeller': 'аппенцеллер', 'argentine': 'аргентинский', 'armenian': 'армянский',
    'australian': 'австралийский', 'austrian': 'австрийский', 'azerbaijani': 'азербайджанский',
    'bakharwal': 'бахарвальский', 'banjara': 'банджарский', 'barak': 'баракский',
    'bavarian': 'баварский', 'belgian': 'бельгийский', 'bosnian': 'боснийский',
    'brazilian': 'бразильский', 'british': 'британский', 'bulgarian': 'болгарский',
    'canadian': 'канадский', 'carpathian': 'карпатский', 'caucasian': 'кавказский',
    'central': 'среднеазиатский', 'chilean': 'чилийский', 'chinese': 'китайский',
    'croatian': 'хорватский', 'czech': 'чешский', 'danish': 'датский',
    'dutch': 'голландский', 'english': 'английский', 'estonian': 'эстонский',
    'finnish': 'финский', 'french': 'французский', 'german': 'немецкий',
    'greek': 'греческий', 'greenland': 'гренландский', 'himalayan': 'гималайский',
    'hungarian': 'венгерский', 'icelandic': 'исландский', 'indian': 'индийский',
    'irish': 'ирландский', 'italian': 'итальянский', 'japanese': 'японский',
    'korean': 'корейский', 'labrador': 'лабрадорский', 'lancashire': 'ланкаширский',
    'mexican': 'мексиканский', 'mongolian': 'монгольский', 'moroccan': 'марокканский',
    'nepalese': 'непальский', 'norwegian': 'норвежский', 'persian': 'персидский',
    'peruvian': 'перуанский', 'polish': 'польский', 'portuguese': 'португальский',
    'pyrenean': 'пиренейский', 'romanian': 'румынский', 'russian': 'русский',
    'scottish': 'шотландский', 'serbian': 'сербский', 'siberian': 'сибирский',
    'slovak': 'словацкий', 'spanish': 'испанский', 'swedish': 'шведский',
    'swiss': 'швейцарский', 'tibetan': 'тибетский', 'turkish': 'турецкий',
    'welsh': 'вельшский', 'yakutian': 'якутский', 'yorkshire': 'йоркширский',
    'west': 'западный', 'east': 'восточный', 'north': 'северный', 'south': 'южный',
    'great': 'большой', 'little': 'малый', 'old': 'старый', 'new': 'новый',
    'black': 'чёрный', 'white': 'белый', 'red': 'рыжий', 'blue': 'голубой',
    'rough': 'жесткошёрстный', 'smooth': 'гладкошёрстный', 'long': 'длинно',
    'short': 'коротко', 'hairless': 'бесшёрстный', 'curly': 'кудрявый',
    'toy': 'той', 'mini': 'мини', 'miniature': 'миниатюрный', 'giant': 'гигантский',
    'standard': 'стандартный', 'medium': 'средний', 'large': 'крупный',
    'small': 'малый', 'italian': 'итальянский', 'maltese': 'мальтийский',
    'belgian': 'бельгийский', 'bulgarian': 'болгарский', 'catalan': 'каталонский',
    'corsican': 'корсиканский', 'cretan': 'критский', 'dalmatian': 'далматинский',
    'egyptian': 'египетский', 'ethiopian': 'эфиопский', 'european': 'европейский',
    'french': 'французский', 'german': 'немецкий', 'hawaiian': 'гавайский',
    'icelandic': 'исландский', 'irish': 'ирландский', 'kurdish': 'курдский',
    'madagascar': 'мадагаскарский', 'maltese': 'мальтийский', 'mediterranean': 'средиземноморский',
    'nordic': 'северный', 'pakistani': 'пакистанский', 'pharaoh': 'фараонов',
    'portuguese': 'португальский', 'sardinian': 'сардинский', 'scottish': 'шотландский',
    'sicilian': 'сицилийский', 'syrian': 'сирийский', 'thai': 'тайский',
    'tunisian': 'тунисский', 'turkish': 'турецкий', 'ukrainian': 'украинский',
    'uzbek': 'узбекский', 'venetian': 'венецианский', 'vietnamese': 'вьетнамский',
}
NOUN = {
    'terrier': 'терьер', 'spaniel': 'спаниель', 'hound': 'гончая', 'mastiff': 'мастиф',
    'bulldog': 'бульдог', 'shepherd': 'овчарка', 'sheepdog': 'овчарка', 'retriever': 'ретривер',
    'pointer': 'пойнтер', 'setter': 'сеттер', 'poodle': 'пудель', 'spitz': 'шпиц',
    'pinscher': 'пинчер', 'schnauzer': 'шнауцер', 'collie': 'колли', 'corgi': 'корги',
    'beagle': 'бигль', 'dog': 'собака', 'wolfhound': 'волкодав', 'laika': 'лайка',
    'herder': 'пастушья собака', 'shepherd dog': 'овчарка', 'cattle dog': 'скотогонная собака',
    'sennenhund': 'зенненхунд', 'bracke': 'бракк', 'dachsbracke': 'таксообразная гончая',
    'teckel': 'такса', 'dachshund': 'такса', 'greyhound': 'грейхаунд', 'whippet': 'уиппет',
    'borzoi': 'борзая', 'saluki': 'салюки', 'afghan hound': 'афганская борзая',
    'water dog': 'водяная собака', 'waterdog': 'водяная собака', 'mountain dog': 'горная собака',
    'livestock guardian': 'сторож скота', 'guardian dog': 'сторожевая собака',
    'sled dog': 'ездовая собака', 'racing dog': 'гоночная собака', 'toy dog': 'той-собака',
    'companion dog': 'собака-компаньон', 'working dog': 'рабочая собака',
    'fighting dog': 'бойцовая собака', 'hunting dog': 'охотничья собака',
    'bird dog': 'подружейная собака', 'gun dog': 'подружейная собака',
    'scenthound': 'гончая по следу', 'sighthound': 'борзая', 'gundog': 'подружейная собака',
    'sheep dog': 'овчарка', 'cattle': 'скотогонная собака', 'herding': 'пастушья собака',
}


KNOWN_RU = {
    'Akbash': 'Акбаш', 'Aksaray Malaklisi': 'Аксарай малаклиси',
    'Alapaha Blue Blood Bulldog': 'Алахапа блю блад бульдог',
    'Alaskan Husky': 'Аляскинский хаски', 'Alaskan Klee Kai': 'Аляскинский кли-кай',
    'American Pit Bull Terrier': 'Американский пит-бультерьер',
    'American Bully': 'Американский булли',
    'American Hairless Terrier': 'Американский голый терьер',
    'American Leopard Hound': 'Американский леопардовый хонд',
    'Anglo-Français de Petite Vénerie': 'Англо-французская малая венерея',
    'Ariège Pointer': 'Арьежский пойнтер', 'Ariégeois': 'Арьежуа',
    'Argentine Pila': 'Аргентинский пила', 'Armant': 'Армант',
    'Armenian Gampr': 'Армянский гампр', 'Askal': 'Аскал',
    'Austrian Black and Tan Hound': 'Австрийская чёрно-подпалая гончая',
    'Xoloitzcuintle': 'Шолоитцкуинтли', 'Xiasi Dog': 'Собака сяси',
    'Xigou': 'Сигоу', 'Zerdava': 'Зердава', 'Alopekis': 'Алопекис',
    'Africanis': 'Африканис', 'Aidi': 'Аиди', 'Affenpinscher': 'Аффенпинчер',
    'Airedale Terrier': 'Эрдельтерьер', 'Appenzeller Sennenhund': 'Аппенцеллер зенненхунд',
    'Alano Español': 'Испанский алано', 'Australian Cattle Dog': 'Австралийский хилер',
    'Australian Stumpy Tail Cattle Dog': 'Австралийская короткохвостая пастушья собака',
    'Australian Silky Terrier': 'Австралийский шелковистый терьер',
    'Black and Tan Coonhound': 'Чёрно-подпалый кунхаунд',
    'Blue Lacy': 'Голубой лейси', 'Boerboel': 'Бурбуль',
    'Catahoula Leopard Dog': 'Катахула леопардовая собака',
    'Chien Français Blanc et Noir': 'Французская бело-чёрная гончая',
    'Chihuahua': 'Чихуахуа', 'Chinese Crested Dog': 'Китайская хохлатая собака',
    'Coton de Tulear': 'Котон-де-тулеар', 'Dingo': 'Динго',
    'Dogue de Bordeaux': 'Бордоский дог', 'Dutch Shepherd': 'Голландская овчарка',
    'English Foxhound': 'Английский фоксхаунд', 'English Setter': 'Английский сеттер',
    'English Springer Spaniel': 'Английский спрингер-спаниель',
    'Entlebucher Mountain Dog': 'Энтлебухер зенненхунд',
    'Eurasier': 'Евразиер', 'Field Spaniel': 'Филд-спаниель',
    'Finnish Lapphund': 'Финский лаппхунд', 'Finnish Spitz': 'Финский шпиц',
    'Flat-Coated Retriever': 'Прямошёрстный ретривер',
    'French Bulldog': 'Французский бульдог', 'German Pinscher': 'Немецкий пинчер',
    'German Shorthaired Pointer': 'Немецкий курцхаар',
    'Glen of Imaal Terrier': 'Глен-оф-Имаал-терьер',
    'Golden Retriever': 'Золотистый ретривер', 'Gordon Setter': 'Гордон-сеттер',
    'Great Dane': 'Немецкий дог', 'Great Pyrenees': 'Пиренейская горная собака',
    'Greenland Dog': 'Гренландская собака', 'Havanese': 'Гаванский бишон',
    'Irish Red and White Setter': 'Ирландский красно-белый сеттер',
    'Irish Terrier': 'Ирландский терьер', 'Irish Water Spaniel': 'Ирландский водяной спаниель',
    'Irish Wolfhound': 'Ирландский волкодав', 'Italian Greyhound': 'Итальянская левретка',
    'Jack Russell Terrier': 'Джек-рассел-терьер', 'Japanese Chin': 'Японский хин',
    'Japanese Spitz': 'Японский шпиц', 'Kangal Shepherd Dog': 'Кангал',
    'Keeshond': 'Кеесхонд', 'Kerry Blue Terrier': 'Керри-блю-терьер',
    'King Charles Spaniel': 'Кинг-чарльз-спаниель', 'Kishu Ken': 'Кисю',
    'Kromfohrländer': 'Кромфорлендер', 'Kuvasz': 'Кувас',
    'Labrador Retriever': 'Лабрадор-ретривер', 'Lagotto Romagnolo': 'Лаготто-романьоло',
    'Lancashire Heeler': 'Ланкаширский хилер', 'Lhasa Apso': 'Лхаса апсо',
    'Lowchen': 'Лёвхен', 'Maltese': 'Мальтийская болонка',
    'Manchester Terrier': 'Манчестер-терьер', 'Maremma Sheepdog': 'Маремма-абруццкая овчарка',
    'Mexican Hairless Dog': 'Мексиканская голая собака',
    'Miniature Bull Terrier': 'Миниатюрный бультерьер',
    'Miniature Pinscher': 'Миниатюрный пинчер', 'Miniature Schnauzer': 'Миниатюрный шнауцер',
    'Neapolitan Mastiff': 'Неаполитанский мастиф', 'Newfoundland': 'Ньюфаундленд',
    'Norfolk Terrier': 'Норфолк-терьер', 'Norwegian Buhund': 'Норвежский бухунд',
    'Norwegian Elkhound': 'Норвежский элкхаунд', 'Norwegian Lundehund': 'Норвежский лундехунд',
    'Nova Scotia Duck Tolling Retriever': 'Новошотландский ретривер',
    'Old English Sheepdog': 'Бобтейл', 'Otterhound': 'Выдровая гончая',
    'Papillon': 'Папильон', 'Pekingese': 'Пекинес', 'Pharaoh Hound': 'Фараонова собака',
    'Plott Hound': 'Плотт-хаунд', 'Pomeranian': 'Померанский шпиц',
    'Portuguese Water Dog': 'Португальская водяная собака',
    'Pug': 'Мопс', 'Puli': 'Пули', 'Pumi': 'Пуми', 'Rottweiler': 'Ротвейлер',
    'Saint Bernard': 'Сенбернар', 'Saluki': 'Салюки', 'Samoyed': 'Самоед',
    'Schipperke': 'Шипперке', 'Scottish Deerhound': 'Шотландская оленья борзая',
    'Scottish Terrier': 'Шотландский терьер', 'Sealyham Terrier': 'Силихем-терьер',
    'Shetland Sheepdog': 'Шелти', 'Shiba Inu': 'Сиба-ину', 'Shih Tzu': 'Ши-тцу',
    'Siberian Husky': 'Сибирский хаски', 'Skye Terrier': 'Скай-терьер',
    'Staffordshire Bull Terrier': 'Стаффордширский бультерьер',
    'Tibetan Mastiff': 'Тибетский мастиф', 'Tibetan Spaniel': 'Тибетский спаниель',
    'Tibetan Terrier': 'Тибетский терьер', 'Vizsla': 'Венгерская выжла',
    'Weimaraner': 'Веймаранер', 'Welsh Corgi': 'Вельш-корги',
    'Welsh Springer Spaniel': 'Вельш-спрингер-спаниель', 'Welsh Terrier': 'Вельш-терьер',
    'West Highland White Terrier': 'Вест-хайленд-уайт-терьер',
    'Whippet': 'Уиппет', 'Wire Fox Terrier': 'Жесткошёрстный фокс-терьер',
    'Wirehaired Pointing Griffon': 'Жесткошёрстный гриффон',
    'Yorkshire Terrier': 'Йоркширский терьер',
    'White Shepherd': 'Белая овчарка',
    'West Country Harrier': 'Уэст-кантри-харриер',
    'Wirehaired Vizsla': 'Жесткошёрстная выжла',
    'New Guinea singing dog': 'Новогвинейская поющая собака',
    'Bavarian Mountain Hound': 'Баварская горная гончая',
    'Pražský Krysařík': 'Пражский крысарик',
    'Burgos Pointer': 'Бургосский пойнтер',
    'Istrian Coarse-haired Hound': 'Истрийская жесткошёрстная гончая',
    'Mi-Ki': 'Ми-ки',
    'Slovak Rough-haired Pointer': 'Словацкий жесткошёрстный пойнтер',
    'Norwegian Elkhound': 'Норвежский серый элкхаунд',
}

GROUP_LABEL = {
    'Группа 1': 'Пастушьи и скотогонные',
    'Группа 2': 'Пинчеры, шнауцеры, молоссы',
    'Группа 3': 'Терьеры',
    'Группа 4': 'Таксы',
    'Группа 5': 'Шпицы и примитивные породы',
    'Группа 6': 'Гончие',
    'Группа 7': 'Легавые',
    'Группа 8': 'Подружейные собаки',
    'Группа 9': 'Декоративные и собаки-компаньоны',
    'Группа 10': 'Борзые',
    'Породы вне классификации FCI': 'Вне классификации FCI',
}

GROUP_TRAITS = {
    'Группа 1': [72, 86, 88, 76, 80, 50],
    'Группа 2': [58, 62, 66, 72, 90, 60],
    'Группа 3': [66, 86, 64, 70, 80, 76],
    'Группа 4': [62, 74, 58, 68, 70, 74],
    'Группа 5': [64, 76, 58, 64, 80, 86],
    'Группа 6': [74, 80, 56, 70, 74, 72],
    'Группа 7': [78, 88, 78, 72, 82, 54],
    'Группа 8': [86, 84, 86, 84, 82, 40],
    'Группа 9': [82, 48, 62, 88, 72, 38],
    'Группа 10': [60, 74, 50, 60, 80, 86],
    'Породы вне классификации FCI': [68, 72, 64, 72, 76, 66],
}

SIZE_BY_GROUP = {
    'Группа 1': 'medium', 'Группа 2': 'large', 'Группа 3': 'small',
    'Группа 4': 'small', 'Группа 5': 'medium', 'Группа 6': 'medium',
    'Группа 7': 'medium', 'Группа 8': 'large', 'Группа 9': 'small',
    'Группа 10': 'large', 'Породы вне классификации FCI': 'medium',
}


SIZE_OVERRIDES = {
    'airedale terrier': 'large', 'affenpinscher': 'small', 'american cocker spaniel': 'small',
    'american water spaniel': 'medium', 'australian cattle dog': 'medium',
    'australian kelpie': 'medium', 'border collie': 'medium', 'boxer': 'large',
    'bulldog': 'medium', 'cavalier king charles spaniel': 'small',
    'cocker spaniel': 'small', 'dalmatian': 'large', 'dobermann': 'large',
    'english springer spaniel': 'medium', 'german shepherd': 'large',
    'golden retriever': 'large', 'labrador retriever': 'large',
    'great dane': 'giant', 'saint bernard': 'giant', 'newfoundland': 'giant',
    'irish wolfhound': 'giant', 'scottish deerhound': 'giant',
    'tibetan mastiff': 'giant', 'english mastiff': 'giant', 'bullmastiff': 'giant',
    'anatolian shepherd': 'giant', 'caucasian shepherd': 'giant',
    'central asian shepherd': 'giant', 'kangal': 'giant', 'akbash': 'giant',
    'great pyrenees': 'giant', 'kuvasz': 'giant', 'komondor': 'giant',
    'leonberger': 'giant', 'newfoundland dog': 'giant', 'bordeaux': 'giant',
    'toy poodle': 'small', 'miniature poodle': 'small', 'standard poodle': 'large',
    'chihuahua': 'small', 'pomeranian': 'small', 'yorkshire terrier': 'small',
    'maltese': 'small', 'pug': 'small', 'shih tzu': 'small', 'havanese': 'small',
    'papillon': 'small', 'pekingese': 'small', 'japanese chin': 'small',
    'bichon frise': 'small', 'coton de tulear': 'small', 'lowchen': 'small',
    'dachshund': 'small', 'west highland white terrier': 'small',
    'scottish terrier': 'small', 'cairn terrier': 'small', 'border terrier': 'small',
    'norfolk terrier': 'small', 'norwich terrier': 'small', 'sealyham terrier': 'small',
    'sky terrier': 'small', 'silky terrier': 'small', 'australian terrier': 'small',
    'tibetan spaniel': 'small', 'tibetan terrier': 'small', 'lhasa apso': 'small',
    'schipperke': 'small', 'miniature pinscher': 'small', 'miniature schnauzer': 'small',
    'french bulldog': 'small', 'boston terrier': 'small', 'pug': 'small',
    'german pinscher': 'medium', 'american staffordshire terrier': 'medium',
    'anglo-français de petite vénerie': 'medium', 'white shepherd': 'medium',
}

GIANT_WORDS = ('mastiff', 'great dane', 'saint bernard', 'newfoundland', 'wolfhound',
               'leonberger', 'bullmastiff', 'anatolian', 'caucasian', 'kangal', 'boerboel',
               'tosa', 'pyrenean', 'kuvasz', 'komondor', 'akbash', 'central asian',
               'tibetan mastiff', 'irish wolfhound', 'scottish deerhound')
SMALL_WORDS = ('toy', 'mini', 'dwarf', 'petit', 'bichon', 'papillon', 'pug', 'chihuahua',
               'pomeranian', 'yorkshire', 'maltese', 'pekingese', 'shih tzu', 'havanese',
               'crest', 'dachshund', 'west highland', 'cairn', 'scottish terrier', 'silky',
               'australian silky', 'japanese chin', 'english toy', 'cavalier', 'prague',
               'russian toy', 'bosnian coarse', 'miniature bull', 'lancashire heeler')


def norm(s: str) -> str:
    s = s.lower().replace('&', ' and ')
    s = re.sub(r'\(.*?\)', '', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    s = re.sub(r'\b(dog|dogs|breed|breeds)\b', '', s)
    return ' '.join(s.split())


def translit(word: str) -> str:
    word = unicodedata.normalize('NFKD', word).encode('ascii', 'ignore').decode()
    table = {
        'a': 'а', 'b': 'б', 'c': 'к', 'd': 'д', 'e': 'е', 'f': 'ф', 'g': 'г',
        'h': 'х', 'i': 'и', 'j': 'ж', 'k': 'к', 'l': 'л', 'm': 'м', 'n': 'н',
        'o': 'о', 'p': 'п', 'q': 'к', 'r': 'р', 's': 'с', 't': 'т', 'u': 'у',
        'v': 'в', 'w': 'в', 'x': 'кс', 'y': 'ы', 'z': 'з',
    }
    return ''.join(table.get(ch, ch) for ch in word.lower())


def translate_name(name: str) -> str:
    if name in KNOWN_RU:
        return KNOWN_RU[name]
    words = [w for w in re.split(r'[\s\-]+', name) if w]
    out = []
    for w in words:
        lw = w.lower().strip(".,'’")
        if lw in ADJ:
            out.append(ADJ[lw])
        elif lw in NOUN:
            out.append(NOUN[lw])
        elif lw in ('and', '&'):
            out.append('и')
        elif lw in ('de', 'du', 'des', 'del', 'della', 'di', 'la', 'le'):
            out.append({'de': 'де', 'du': 'дю', 'des': 'де', 'del': 'дель',
                        'della': 'делла', 'di': 'ди', 'la': 'ла', 'le': 'ле'}[lw])
        elif lw in ('dog', 'dogs'):
            out.append('собака')
        else:
            out.append(translit(w))
    result = ' '.join(out)
    # Первое слово с заглавной, остальные как есть
    if result:
        result = result[0].upper() + result[1:]
    return result


def slugify(name: str) -> str:
    s = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-zA-Z0-9]+', '_', s).strip('_').lower()
    return s or 'breed'


def infer_size(name: str, fci_group: str) -> str:
    low = name.lower()
    if low in SIZE_OVERRIDES:
        return SIZE_OVERRIDES[low]
    if any(w in low for w in GIANT_WORDS):
        return 'giant'
    if any(w in low for w in SMALL_WORDS):
        return 'small'
    return SIZE_BY_GROUP.get(fci_group, 'medium')


def hash_variation(seed: str, i: int) -> int:
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return ((h >> (i * 3)) % 17) - 8


def archetype_for(group: str, size: str) -> str:
    base = {
        'Группа 1': 'Пастуший стратег', 'Группа 2': 'Спокойный страж',
        'Группа 3': 'Энергичный терьер', 'Группа 4': 'Охотник-копатель',
        'Группа 5': 'Северный самостоятельный', 'Группа 6': 'Следопыт',
        'Группа 7': 'Полевой охотник', 'Группа 8': 'Водный оптимист',
        'Группа 9': 'Комнатный компаньон', 'Группа 10': 'Борзый аристократ',
        'Породы вне классификации FCI': 'Редкий самородок',
    }.get(group, 'Редкий самородок')
    if size == 'giant':
        return base + '-великан'
    if size == 'small' and group not in ('Группа 9',):
        return 'Миниатюрный ' + base.lower()
    return base


def description_for(group: str, origin: str, size: str) -> str:
    if not origin:
        return 'Порода или тип, включённая в список пород собак Википедии. Происхождение не указано; данные о характере ограничены, профиль ниже — ориентир.'
    org = origin
    if group == 'Группа 1':
        return f'Пастушья порода из {org}. Внимательная, энергичная и сильно привязанная к делу; нуждается в ежедневной умственной и физической нагрузке.'
    if group == 'Группа 2':
        return f'Молосская порода из {org}. Спокойная, уверенная и наблюдательная; при правильной социализации надёжный компаньон.'
    if group == 'Группа 3':
        return f'Терьер из {org}. Смелый, энергичный и самостоятельный; требует обучения и безопасного места для активности.'
    if group == 'Группа 4':
        return f'Охотничья порода из {org}. Самостоятельная и смелая, с сильным инстинктом преследования.'
    if group == 'Группа 5':
        return f'Шпиц или примитивная порода из {org}. Крепкая, самостоятельная, с выраженным чувством территории.'
    if group == 'Группа 6':
        return f'Гончая порода из {org}. Отличный нюх, выносливость и дружелюбие; нуждается в длинных прогулках.'
    if group == 'Группа 7':
        return f'Легавая порода из {org}. Энергичная и внимательная, с врождённым поиском и стойкой.'
    if group == 'Группа 8':
        return f'Подружейная порода из {org}. Общительная, энергичная и легко обучаемая; любит воду и поиск.'
    if group == 'Группа 9':
        return f'Порода-компаньон из {org}. Ориентирована на человека, ласкова и хорошо подходит для квартиры.'
    if group == 'Группа 10':
        return f'Борзая порода из {org}. Тихая, независимая и стремительная; нуждается в регулярном беге.'
    return f'Порода или тип из {org}. Включена в список пород собак Википедии; данные о характере ограничены, профиль ниже — ориентир.'


def main() -> int:
    fci_by_en = {norm(x['en']): x for x in FCI if x['en']}
    fci_by_ru = {x['ru'].lower(): x for x in FCI}
    existing_by_en = {norm(b['en']): b for b in EXISTING}
    existing_by_wiki = {b['wiki'].replace('_', ' ').lower(): b for b in EXISTING}

    used_ids = {b['id'] for b in EXISTING}
    out = list(EXISTING)
    stats = {'existing': 0, 'fci_en': 0, 'fci_ru': 0, 'translated': 0}

    for name, wiki in EN:
        key = norm(name)
        if key in existing_by_en:
            stats['existing'] += 1
            continue
        wiki_key = wiki.replace('_', ' ').lower()
        if wiki_key in existing_by_wiki:
            stats['existing'] += 1
            continue

        fci = fci_by_en.get(key)
        match = 'fci_en' if fci else None
        ru_guess = translate_name(name)
        if not fci and ru_guess.lower() in fci_by_ru:
            fci = fci_by_ru[ru_guess.lower()]
            match = 'fci_ru'
        if not fci:
            # пробуем без первой части (например, "Appenzeller Sennenhund" -> "Sennenhund")
            for candidate in (ru_guess.lower(), ru_guess.lower().replace('  ', ' ')):
                if candidate in fci_by_ru:
                    fci = fci_by_ru[candidate]
                    match = 'fci_ru'
                    break

        group = fci['group'] if fci else 'Породы вне классификации FCI'
        origin = fci['origin'] if fci else ''
        ru = fci['ru'] if fci else ru_guess
        if fci:
            stats[match] += 1
        else:
            stats['translated'] += 1

        size = infer_size(name, group)
        traits = GROUP_TRAITS.get(group, GROUP_TRAITS['Породы вне классификации FCI'])[:]
        traits = [max(0, min(100, t + hash_variation(name, i))) for i, t in enumerate(traits)]

        if fci:
            year = fci.get('year', '').strip().replace(' ', '–')
            if group == 'Породы вне классификации FCI':
                history = 'Порода не признана FCI.'
            else:
                label = GROUP_LABEL.get(group, group)
                history = f"Порода признана FCI (группа «{label}»{', ' + year if year else ''})."
        else:
            history = 'Порода или тип включена в список пород собак Википедии; в классификации FCI не числится.'

        base_id = slugify(name)
        breed_id = base_id
        n = 2
        while breed_id in used_ids:
            breed_id = f'{base_id}_{n}'
            n += 1
        used_ids.add(breed_id)

        out.append({
            'id': breed_id,
            'ru': ru,
            'en': name,
            'wiki': wiki,
            'origin': origin,
            'group': size,
            'archetype': archetype_for(group, size),
            'desc': description_for(group, origin, size),
            'history': history,
            'traits': traits,
            'facts': [],
        })

    OLD['breeds'] = out
    OLD['catalogNote'] = 'Полный список пород из Википедии; для редких пород профиль оценочный.'
    DOGS_PATH.write_text(json.dumps(OLD, ensure_ascii=False, indent=1), encoding='utf-8')
    print('stats', stats, 'total', len(out))
    print('sample translated:')
    for b in out[-15:]:
        print(' ', b['ru'], '|', b['en'], '|', b['group'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
