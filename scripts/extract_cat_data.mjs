// Извлекает данные кошек из готового cat-breed-quiz-science.html в src/data/cats.json
import fs from 'node:fs';

const html = fs.readFileSync(new URL('../download/cat-breed-quiz-science.html', import.meta.url), 'utf8');
const startMarker = 'const TRAIT_META = [';
const endMarker = 'const breedPhotosCache = new Map()';
const start = html.indexOf(startMarker);
const end = html.indexOf(endMarker);
if (start < 0 || end < 0) throw new Error('markers not found');

const code = html.slice(start, end);
const fn = new Function(code + '\nreturn { TRAIT_META, CATALOG_FILTERS, QUESTIONS, COAT_LABELS, RAW_BREEDS, BREED_FACTS, BREEDS, BREED_PHOTO_URLS };');
const data = fn();

const traitKeys = data.TRAIT_META.map(t => t.key);
const traitLabels = Object.fromEntries(data.TRAIT_META.map(t => [t.key, t.label]));
const traitColors = Object.fromEntries(data.TRAIT_META.map(t => [t.key, t.color]));

const breeds = data.BREEDS.map(b => ({
  id: b.id,
  ru: b.ru,
  en: b.enName,
  wiki: b.wiki,
  origin: b.origin,
  group: b.coat,
  groupLabel: b.coatLabel,
  wild: !!b.isWild,
  archetype: b.archetype,
  desc: b.desc,
  traits: traitKeys.map(k => b.traits[k]),
  facts: data.BREED_FACTS[b.id] || []
}));

const out = {
  id: 'cats',
  nav: 'Кошки',
  icon: '🐱',
  title: 'Какой ты кот по породе?',
  subtitle: '10 вопросов · 79 пород · научная база',
  traitKeys,
  traitLabels,
  traitColors,
  questions: data.QUESTIONS,
  breeds,
  photoUrls: data.BREED_PHOTO_URLS,
  groupLabels: data.COAT_LABELS,
  filters: [
    { id: 'all', label: 'Все' },
    ...data.CATALOG_FILTERS.filter(f => f.id !== 'all').map(f => ({ id: f.id, label: f.label }))
  ],
  scienceIntro: 'Шкалы «социальность к людям», «активность/игривость», «страх» и «агрессия к людям» устойчиво выделяются в опроснике Fe-BARQ; в исследовании 4 316 кошек и 26 групп пород между ними обнаружены статистически значимые межпородные различия (Mikkola et al., 2021).',
  scienceOutro: 'Наследуемость поведенческих признаков у кошек оценивается в 0,4–0,53 (Salonen et al., 2019): порода задаёт склонности, но примерно половина различий — среда и опыт. Поэтому портрет вероятностный, а не окончательный.',
  sources: [
    'Litchfield C.A., Quinton G., Tindle H., Chiera B., Kikillus K.H., Roetman P. (2017). The «Feline Five»: An exploration of personality in pet cats (Felis catus). PLoS ONE 12(8): e0183455.',
    'Mikkola S., Salonen M., Hakanen E., Sulkama S., Lohi H. (2021). Reliability and Validity of Seven Feline Behavior and Personality Traits. Animals 11(7): 1991.',
    'Salonen M., Vapalahti K., Tiira K., Mäki-Tanila A., Lohi H. (2019). Breed differences of heritable behaviour traits in cats. Scientific Reports 9: 7949.'
  ]
};

fs.writeFileSync(new URL('../src/animal-quiz/data/cats.json', import.meta.url), JSON.stringify(out, null, 1));
console.log('cats:', out.breeds.length, 'breeds,', out.questions.length, 'questions, photoUrls:', Object.keys(out.photoUrls).length);
