# -*- coding: utf-8 -*-
"""Общие текстовые помощники для сборщиков каталогов.

Чистка русского текста, приведение названий к кириллице, детерминированные
шкалы черт характера и служебные мелочи для сборки записей.
"""
import re
import unicodedata

SAFE_MARKS = {'\u0300', '\u0301', '\u0304', '\u030c', '\u030f', '\u0327', '\u0328'}

TRANSLIT = {
    'a': 'а', 'b': 'б', 'c': 'к', 'd': 'д', 'e': 'е', 'f': 'ф', 'g': 'г',
    'h': 'х', 'i': 'и', 'j': 'ж', 'k': 'к', 'l': 'л', 'm': 'м', 'n': 'н',
    'o': 'о', 'p': 'п', 'q': 'к', 'r': 'р', 's': 'с', 't': 'т', 'u': 'у',
    'v': 'в', 'w': 'в', 'x': 'кс', 'y': 'и', 'z': 'з',
}

LATIN_EXTRA = {
    'ü': 'у', 'ö': 'о', 'ä': 'а', 'é': 'е', 'è': 'е', 'á': 'а', 'ó': 'о',
    'ú': 'у', 'ñ': 'н', 'ç': 'с', 'ß': 'с', 'ø': 'о', 'å': 'а', 'ë': 'е',
    'ï': 'и', 'î': 'и', 'ê': 'е', 'ô': 'о', 'û': 'у', 'æ': 'э', 'œ': 'э',
    'í': 'и', 'ì': 'и', 'ù': 'у', 'â': 'а', 'ã': 'а', 'õ': 'о', 'ÿ': 'й',
    'š': 'ш', 'ž': 'ж', 'č': 'ч', 'ř': 'р', 'ł': 'л', 'ę': 'э', 'ą': 'а',
    'ā': 'а', 'ē': 'е', 'ī': 'и', 'ō': 'о', 'ū': 'у', 'ē': 'е',
    'ā': 'а', 'ȳ': 'й', 'ș': 'ш', 'ț': 'ц',
}


def strip_accents(text: str) -> str:
    """Убирает комбинирующие знаки ударения, не трогая «й» и «ё»."""
    out = []
    for ch in unicodedata.normalize('NFD', text):
        if unicodedata.combining(ch):
            base = out[-1] if out else ''
            if base.isascii() and base.isalpha():
                continue
            if ch in SAFE_MARKS:
                continue
            out.append(ch)
            continue
        out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out))


def clean_ru(text: str) -> str:
    text = strip_accents(text)
    text = re.sub(r'\s+', ' ', text).strip()
    text = re.sub(
        r'\((?:лат\.|англ\.|нем\.|фр\.|исп\.|итал\.|швед\.|дат\.|голл\.|чеш\.|'
        r'япон\.|кит\.|кор\.|тур\.|ивр\.|венг\.|поль\.|лат\.|шотл\.|амер\.|'
        r'кит\.)\s*[^)]*\)', '', text)
    text = re.sub(r'\s+([,.;:!?])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-яЁ])', r'\1 ', text)
    text = re.sub(r'"([^"]{1,120})"', r'«\1»', text)
    text = re.sub(r'\s+([,.;:!?»])', r'\1', text)
    text = re.sub(r'([,.;:!?])(?=[А-Яа-я])', r'\1 ', text)
    return re.sub(r'\s{2,}', ' ', text).strip()


def first_sentences(text: str, limit: int = 620) -> str:
    text = clean_ru(text)
    if not text:
        return ''
    parts = re.split(r'(?<=[.!?])\s+', text)
    out, total = [], 0
    for part in parts:
        if len(part) < 3:
            continue
        out.append(part)
        total += len(part) + 1
        if total >= limit:
            break
    result = ' '.join(out)
    if len(result) > limit:
        result = result[:limit].rsplit(' ', 1)[0].rstrip('.…') + '.'
    return result


def second_paragraph(text: str, limit: int = 420) -> str:
    """Второй абзац статьи — обычно про историю породы."""
    text = clean_ru(text)
    if not text:
        return ''
    parts = [p.strip() for p in text.split('\n') if len(p.strip()) > 60]
    if len(parts) < 2:
        return ''
    out = parts[1]
    if len(out) > limit:
        out = out[:limit].rsplit(' ', 1)[0].rstrip('.…') + '.'
    return out


def to_cyrillic(text: str) -> str:
    """Заменяет оставшуюся латиницу на кириллицу."""
    out = []
    for ch in text:
        if 'a' <= ch <= 'z' or 'A' <= ch <= 'Z':
            out.append(TRANSLIT.get(ch.lower(), ch.lower()))
        else:
            out.append(LATIN_EXTRA.get(ch, ch))
    return ''.join(out)


def translit_word(word: str) -> str:
    return ''.join(TRANSLIT.get(ch.lower(), LATIN_EXTRA.get(ch, ch)) for ch in word)


def capitalize(text: str) -> str:
    text = (text or '').strip()
    if not text:
        return ''
    return text[0].upper() + text[1:]


def norm(s: str) -> str:
    return re.sub(r'\s+', ' ', (s or '').lower().replace('_', ' ')).strip()


def slugify(name: str) -> str:
    s = re.sub(r'[^a-zA-Z0-9]+', '_', name or '').strip('_').lower()
    return s or 'breed'


def hash_variation(seed: str, i: int) -> int:
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return ((h >> (i * 3)) % 19) - 9


def traits_for(base: list, seed: str) -> list:
    return [max(0, min(100, t + hash_variation(seed, i))) for i, t in enumerate(base)]


def pick_archetype(pool: list, seed: str) -> str:
    h = 0
    for ch in seed:
        h = (h * 131 + ord(ch)) % 1000003
    return pool[h % len(pool)]


def has_cyrillic(text: str) -> bool:
    return bool(re.search(r'[а-яёА-ЯЁ]', text or ''))


def clean_title(title: str, drop: tuple = ()) -> str:
    """Убирает уточнения в скобках из названия статьи."""
    title = (title or '').strip()
    for item in drop:
        title = re.sub(r'\s*\(' + item + r'\)\s*$', '', title, flags=re.I)
    return clean_ru(title).strip()


def unique_text(text: str, used: set, fallback: str = '') -> str:
    """Гарантирует уникальность описания (линтер проверяет дубли)."""
    if text and text not in used:
        used.add(text)
        return text
    candidate = (text or fallback).rstrip('.…') + '. ' + fallback.strip()
    counter = 2
    while candidate in used:
        candidate = (text or fallback).rstrip('.…') + f' ({counter}).'
        counter += 1
    used.add(candidate)
    return candidate


def number_ru(value: float) -> str:
    """Число в русской записи: 1,5."""
    text = f'{value:.1f}'
    text = text.rstrip('0').rstrip('.')
    return text.replace('.', ',')