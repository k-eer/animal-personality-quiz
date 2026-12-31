(function () {
    'use strict';

    // =========================================================================
    // 1. КОНФИГУРАЦИЯ ВИДОВ
    // =========================================================================
    const SPECIES = window.SPECIES_DATA;
    const SPECIES_IDS = Object.keys(SPECIES);
    const NOUN = { parrots: 'вида' };
    const SEARCH_SUFFIX = {
        cats: 'кошка порода', dogs: 'собака порода', horses: 'лошадь порода',
        rabbits: 'кролик порода', parrots: 'попугай'
    };
    const SPECIES_TAG = {
        cats: 'Feline Five · Fe-BARQ', dogs: 'C-BARQ · генетика поведения',
        horses: 'HPQ · 1223 лошади', rabbits: 'Ellis 2020 · Andersson 2014',
        parrots: 'Grant 2024 · 4 измерения'
    };

    const state = {
        speciesId: 'cats',
        sessionQuestions: [],
        currentIndex: 0,
        answers: [],
        userVec: null,
        topMatches: [],
        activeBreed: null,
        matchPercent: null,
        openedFromCatalog: false,
        photos: [],
        photoIndex: 0,
        photoLoadId: 0,
        photoImage: null,
        photoCorsOk: false,
        filter: 'all',
        photoShown: false,
        toastTimeout: null
    };

    const $ = (id) => document.getElementById(id);

    const screenStart = $('screen-start');
    const screenQuiz = $('screen-quiz');
    const screenResult = $('screen-result');
    const screenCatalog = $('screen-catalog');

    const speciesGrid = $('species-grid');
    const quizSpeciesIcon = $('quiz-species-icon');
    const quizSpeciesName = $('quiz-species-name');
    const questionCounter = $('question-counter');
    const progressBar = $('progress-bar');
    const questionContainer = $('question-container');
    const questionText = $('question-text');
    const answersList = $('answers-list');
    const btnQuizBack = $('btn-quiz-back');

    const resultTopNav = $('result-top-nav');
    const resultMatchBadge = $('result-match-badge');
    const resultGroupBadge = $('result-group-badge');
    const resultOriginBadge = $('result-origin-badge');
    const resultTitle = $('result-title');
    const resultEnName = $('result-en-name');
    const resultArchetype = $('result-archetype');
    const resultDescription = $('result-description');
    const resultHistory = $('result-history');
    const historyText = $('history-text');
    const resultWhy = $('result-why');
    const whyText = $('why-text');
    const resultCare = $('result-care');
    const careList = $('care-list');
    const scienceList = $('science-list');
    const scienceSources = $('science-sources');
    const runnerUpsSection = $('runner-ups-section');
    const runnerUpsList = $('runner-ups-list');
    const traitsContainer = $('traits-container');

    const photoSkeleton = $('photo-skeleton');
    const photoError = $('photo-error');
    const breedPhoto = $('breed-photo');
    const btnRetryPhoto = $('btn-retry-photo');
    const btnNextPhoto = $('btn-next-photo');
    const btnNextPhotoText = $('btn-next-photo-text');
    const btnGoogleImages = $('btn-google-images');
    const btnShare = $('btn-share');
    const btnDownload = $('btn-download');
    const btnRestart = $('btn-restart');

    const catalogSearch = $('catalog-search');
    const catalogFiltersEl = $('catalog-filters');
    const catalogGrid = $('catalog-grid');
    const catalogCountBadge = $('catalog-count-badge');
    const catalogTitle = $('catalog-title');
    const catalogSubtitle = $('catalog-subtitle');
    const catalogSpeciesIcon = $('catalog-species-icon');

    const toastEl = $('toast');
    const toastIcon = $('toast-icon');
    const toastMessage = $('toast-message');

    function getSp() { return SPECIES[state.speciesId]; }
    function getIcon() { return getSp().icon; }
    function getNoun() { return NOUN[state.speciesId] || 'породы'; }

    // =========================================================================
    // 2. УТИЛИТЫ
    // =========================================================================
    function shuffleArray(arr) {
        const a = [...arr];
        for (let i = a.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [a[i], a[j]] = [a[j], a[i]];
        }
        return a;
    }

    function showToast(message, icon = '✅') {
        toastIcon.textContent = icon;
        toastMessage.textContent = message;
        toastEl.classList.remove('translate-y-20', 'opacity-0');
        toastEl.classList.add('translate-y-0', 'opacity-100');
        clearTimeout(state.toastTimeout);
        state.toastTimeout = setTimeout(() => {
            toastEl.classList.add('translate-y-20', 'opacity-0');
            toastEl.classList.remove('translate-y-0', 'opacity-100');
        }, 2600);
    }

    function showScreen(screen) {
        [screenStart, screenQuiz, screenResult, screenCatalog].forEach(s => s.classList.add('hidden'));
        screen.classList.remove('hidden');
        screen.classList.remove('animate-fade-in');
        void screen.offsetWidth;
        screen.classList.add('animate-fade-in');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    function escapeHtml(str) {
        return String(str).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    }

    // =========================================================================
    // 3. СТАРТОВЫЙ ЭКРАН: КАРТОЧКИ ВИДОВ
    // =========================================================================
    function renderSpeciesGrid() {
        speciesGrid.innerHTML = '';
        SPECIES_IDS.forEach((id, idx) => {
            const sp = SPECIES[id];
            const card = document.createElement('div');
            card.className = 'species-card species-card-in p-4 rounded-2xl bg-cream-100/85 border border-cream-200 cursor-pointer' +
                (SPECIES_IDS.length % 2 === 1 && idx === SPECIES_IDS.length - 1 ? ' sm:col-span-2' : '');
            card.dataset.start = id;
            card.style.setProperty('--i', idx);
            card.setAttribute('role', 'button');
            card.setAttribute('tabindex', '0');
            card.innerHTML = `
                <div class="flex items-center gap-3">
                    <span class="text-3xl leading-none">${sp.icon}</span>
                    <div class="min-w-0 flex-1">
                        <p class="font-display font-extrabold text-espresso-900 text-[15px]">${escapeHtml(sp.nav)}</p>
                        <p class="text-[11px] text-espresso-700 mt-0.5">${sp.breeds.length} ${pluralUnit(sp, sp.breeds.length)} · ${sp.questions.length} ${pluralQuestions(sp.questions.length)}</p>
                    </div>
                    <span class="text-terracotta-500 text-lg">→</span>
                </div>
                <div class="mt-2 flex items-center justify-between gap-2">
                    <span class="text-[10px] text-espresso-700/60 truncate">${escapeHtml(SPECIES_TAG[id] || '')}</span>
                    <button type="button" data-catalog="${id}" class="flex-shrink-0 text-[11px] font-semibold text-terracotta-600 hover:text-terracotta-500 transition-colors cursor-pointer">Каталог →</button>
                </div>
            `;
            card.addEventListener('click', (e) => {
                if (e.target.closest('[data-catalog]')) return;
                selectSpecies(id);
            });
            card.addEventListener('keydown', (e) => {
                if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectSpecies(id); }
            });
            speciesGrid.appendChild(card);
        });
        speciesGrid.querySelectorAll('[data-catalog]').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                openCatalog(btn.dataset.catalog);
            });
        });
    }

    function pluralUnit(sp, n) {
        const one = sp.unit === 'species' ? 'вид' : 'порода';
        const few = sp.unit === 'species' ? 'вида' : 'породы';
        const many = sp.unit === 'species' ? 'видов' : 'пород';
        const mod10 = n % 10, mod100 = n % 100;
        if (mod10 === 1 && mod100 !== 11) return one;
        if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return few;
        return many;
    }

    function pluralQuestions(n) {
        const mod10 = n % 10, mod100 = n % 100;
        if (mod10 === 1 && mod100 !== 11) return 'вопрос';
        if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return 'вопроса';
        return 'вопросов';
    }

    function selectSpecies(id) {
        if (!SPECIES[id]) return;
        state.speciesId = id;
        const sp = getSp();
        quizSpeciesIcon.textContent = sp.icon;
        quizSpeciesName.textContent = sp.nav;
        startNewSession();
        showScreen(screenQuiz);
        renderQuestion();
    }

    // =========================================================================
    // 4. ЛОГИКА ТЕСТА
    // =========================================================================
    function startNewSession() {
        const sp = getSp();
        state.sessionQuestions = shuffleArray(sp.questions.map(q => ({ ...q, options: shuffleArray(q.options) })));
        state.currentIndex = 0;
        state.answers = new Array(state.sessionQuestions.length).fill(null);
        state.userVec = null;
        state.topMatches = [];
        state.activeBreed = null;
        state.matchPercent = null;
        state.openedFromCatalog = false;
    }

    function renderQuestion() {
        const q = state.sessionQuestions[state.currentIndex];
        const total = state.sessionQuestions.length;
        questionCounter.textContent = `Вопрос ${state.currentIndex + 1} из ${total}`;
        progressBar.style.width = `${((state.currentIndex + 1) / total) * 100}%`;
        btnQuizBack.disabled = state.currentIndex === 0;

        questionContainer.classList.remove('animate-fade-in');
        void questionContainer.offsetWidth;
        questionContainer.classList.add('animate-fade-in');

        questionText.textContent = q.text;
        answersList.innerHTML = '';
        const letters = ['А', 'Б', 'В', 'Г', 'Д'];

        q.options.forEach((opt, idx) => {
            const isSelected = state.answers[state.currentIndex] === idx;
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = `answer-in answer-btn w-full text-left p-3.5 sm:p-4 rounded-2xl border border-cream-200 bg-white flex items-start gap-3 cursor-pointer ${isSelected ? 'selected' : ''}`;
            btn.style.animationDelay = `${idx * 55}ms`;
            btn.innerHTML = `
                <span class="flex-shrink-0 w-7 h-7 rounded-xl bg-cream-100 text-espresso-800 font-bold text-xs flex items-center justify-center mt-0.5 border border-cream-200/80">${letters[idx]}</span>
                <span class="text-sm sm:text-[15px] text-espresso-900 leading-snug font-medium">${escapeHtml(opt.text)}</span>
            `;
            btn.addEventListener('click', () => {
                Array.from(answersList.children).forEach(el => el.classList.remove('selected'));
                btn.classList.add('selected');
                state.answers[state.currentIndex] = idx;
                setTimeout(() => {
                    if (state.currentIndex < state.sessionQuestions.length - 1) {
                        state.currentIndex++;
                        renderQuestion();
                    } else {
                        finishQuiz();
                    }
                }, 190);
            });
            answersList.appendChild(btn);
        });
    }

    function traitRange(sp, key) {
        // Достижимый диапазон шкалы: сумма минимумов и максимумов по всем вопросам.
        let lo = 0, hi = 0;
        sp.questions.forEach(q => {
            let mn = Infinity, mx = -Infinity;
            q.options.forEach(o => {
                const v = o.d[key] || 0;
                if (v < mn) mn = v;
                if (v > mx) mx = v;
            });
            lo += mn;
            hi += mx;
        });
        return { lo: lo, hi: hi };
    }


    // Резкость ожиданий: 2 даёт достижимость всех пород (1858 из 1858).
    const EXPECT_BETA = 2;

    function expectedDeltas(q, pre, keys, traits) {
        // Какие дельты ответа ожидает профиль породы на этом вопросе:
        // softmax-взвешенное среднее по вариантам ответа.
        const n = q.options.length;
        const pref = keys.map((k, ti) => (traits[ti] - 50) / 50);
        const a = new Array(n);
        let maxA = -Infinity;
        for (let r = 0; r < n; r++) {
            let s = 0;
            for (let ti = 0; ti < keys.length; ti++) {
                s += ((q.options[r].d[keys[ti]] || 0) - pre.mean[ti]) * pref[ti];
            }
            a[r] = s / pre.norm;
            if (a[r] > maxA) maxA = a[r];
        }
        let sum = 0;
        const p = new Array(n);
        for (let r = 0; r < n; r++) {
            p[r] = Math.exp(EXPECT_BETA * (a[r] - maxA));
            sum += p[r];
        }
        const E = new Array(keys.length).fill(0);
        for (let r = 0; r < n; r++) {
            const w = p[r] / sum;
            for (let ti = 0; ti < keys.length; ti++) E[ti] += w * (q.options[r].d[keys[ti]] || 0);
        }
        return E;
    }

    function questionModel(q, keys) {
        // Среднее и разброс дельт вариантов: по ним считается, насколько
        // ответ «в сторону» профиля породы.
        const mean = keys.map(() => 0);
        q.options.forEach(o => keys.forEach((k, ti) => { mean[ti] += (o.d[k] || 0); }));
        for (let ti = 0; ti < keys.length; ti++) mean[ti] /= q.options.length;
        let norm = 0;
        keys.forEach((k) => {
            let mn = Infinity, mx = -Infinity;
            q.options.forEach(o => { const v = o.d[k] || 0; if (v < mn) mn = v; if (v > mx) mx = v; });
            norm += (mx - mn) * (mx - mn);
        });
        return { mean, norm: Math.sqrt(norm) || 1 };
    }

    function finishQuiz() {
        const sp = getSp();
        const keys = sp.traitKeys;
        const ranges = {};
        keys.forEach(k => { ranges[k] = traitRange(sp, k); });
        const sums = {};
        keys.forEach(k => { sums[k] = 0; });
        state.answers.forEach((optIdx, qIdx) => {
            if (optIdx === null) return;
            const deltas = state.sessionQuestions[qIdx].options[optIdx].d;
            keys.forEach(k => { sums[k] += (deltas[k] || 0); });
        });
        const userVec = {};
        keys.forEach(k => {
            const r = ranges[k];
            const s = sums[k];
            // Аффинная нормировка по достижимому диапазону шкалы: lo -> 0,
            // hi -> 100. Отображение линейное и без обрезания, поэтому любой
            // набор ответов даёт свою точку шкалы, а крайние профили пород
            // (например, сфинкс) достижимы так же, как средние.
            const span = r.hi - r.lo;
            const v = span !== 0 ? 100 * (s - r.lo) / span : 50;
            userVec[k] = Math.max(0, Math.min(100, Math.round(v)));
        });

        // Предметное сопоставление: для каждой породы считаем ожидаемые
        // ответы на вопросы и сравниваем их с ответами человека. Так
        // различаются и породы с близкими профилями, которые по шести
        // шкалам никогда не могут быть ближайшими.
        const models = state.sessionQuestions.map(q => questionModel(q, keys));
        const answered = [];
        let worstTotal = 0;
        state.answers.forEach((optIdx, qIdx) => {
            if (optIdx === null) return;
            const q = state.sessionQuestions[qIdx];
            const d = q.options[optIdx].d;
            answered.push({ q, d, model: models[qIdx] });
            let worst = 0;
            q.options.forEach(o => {
                let s = 0;
                keys.forEach(k => { const diff = (d[k] || 0) - (o.d[k] || 0); s += diff * diff; });
                if (s > worst) worst = s;
            });
            worstTotal += worst;
        });

        const scored = sp.breeds.map(breed => {
            let itemCost = 0;
            for (const a of answered) {
                const E = expectedDeltas(a.q, a.model, keys, breed.traits);
                let s = 0;
                keys.forEach((k, ti) => { const diff = (a.d[k] || 0) - E[ti]; s += diff * diff; });
                itemCost += s;
            }
            let sumSq = 0;
            keys.forEach(k => { const diff = userVec[k] - breed.traits[keys.indexOf(k)]; sumSq += diff * diff; });
            const dist = Math.sqrt(sumSq);
            const rawSim = worstTotal > 0 ? Math.max(0, 1 - itemCost / worstTotal) : 1;
            const percent = Math.min(99, Math.max(60, Math.round(62 + rawSim * 37)));
            // При равной предметной близости решает расстояние по шкалам.
            return { breed, dist, percent, score: itemCost + 0.002 * sumSq };
        });
        scored.sort((a, b) => a.score - b.score);
        state.userVec = userVec;
        state.topMatches = scored.slice(0, 3);
        state.openedFromCatalog = false;
        openBreedCard(state.topMatches[0].breed, state.topMatches[0].percent, true);
    }

    // =========================================================================
    // 5. КАРТОЧКА ПОРОДЫ
    // =========================================================================
    function openBreedCard(breed, matchPercent = null, showRunnerUps = false) {
        const sp = getSp();
        state.activeBreed = breed;
        state.matchPercent = matchPercent;
        if (matchPercent === null) state.userVec = null;

        btnGoogleImages.href = `https://www.google.com/search?tbm=isch&q=${encodeURIComponent(breed.ru + ' ' + (SEARCH_SUFFIX[state.speciesId] || ''))}`;

        if (state.openedFromCatalog) {
            resultTopNav.classList.remove('hidden');
            resultTopNav.classList.add('flex');
        } else {
            resultTopNav.classList.add('hidden');
            resultTopNav.classList.remove('flex');
        }

        if (matchPercent !== null) {
            resultMatchBadge.innerHTML = `Совпадение <span id="match-num">0</span> %`;
            resultMatchBadge.classList.remove('hidden');
            countUp($('match-num'), matchPercent, '');
            if (!state.openedFromCatalog) launchConfetti();
        } else {
            resultMatchBadge.classList.add('hidden');
        }

        resultGroupBadge.textContent = sp.groupLabels[breed.group] || breed.group;
        if (breed.origin) {
            resultOriginBadge.textContent = `🌍 ${breed.origin}`;
            resultOriginBadge.classList.remove('hidden');
        } else {
            resultOriginBadge.classList.add('hidden');
        }
        resultTitle.textContent = breed.ru;
        resultEnName.textContent = breed.en;
        resultArchetype.textContent = `✨ ${breed.archetype}`;
        resultDescription.textContent = breed.desc;

        if (breed.history) {
            resultHistory.classList.remove('hidden');
            historyText.textContent = breed.history;
        } else {
            resultHistory.classList.add('hidden');
        }

        resultWhy.classList.remove('hidden');
        whyText.textContent = buildWhyYou(breed, state.userVec);

        resultCare.classList.remove('hidden');
        careList.innerHTML = buildCareTips(breed).map(t => `<li class="flex gap-2"><span class="text-terracotta-500 mt-0.5">•</span><span>${escapeHtml(t)}</span></li>`).join('');

        scienceList.innerHTML = buildScience(breed, matchPercent).map(t => `<li class="flex gap-2"><span class="text-terracotta-500 mt-0.5">•</span><span>${escapeHtml(t)}</span></li>`).join('');
        scienceSources.innerHTML = sp.sources.map(s => `<p>${escapeHtml(s)}</p>`).join('');

        const scienceMapping = $('science-mapping');
        if (scienceMapping && sp.traitMapping) {
            const traitLabels = sp.traitLabels || {};
            const rows = Object.keys(sp.traitMapping).map(key => {
                const name = traitLabels[key] || key;
                return `<p><span class="font-semibold">${escapeHtml(name)}:</span> ${escapeHtml(sp.traitMapping[key])}</p>`;
            }).join('');
            scienceMapping.innerHTML = `<p class="font-semibold mb-1">Сопоставление шкал теста с исследованиями</p>${rows}`;
        }

        if (showRunnerUps && state.topMatches.length >= 3) {
            runnerUpsSection.classList.remove('hidden');
            runnerUpsList.innerHTML = '';
            state.topMatches.forEach((item, idx) => {
                if (item.breed.id === breed.id) return;
                const card = document.createElement('button');
                card.type = 'button';
                card.className = 'card-in text-left p-2.5 rounded-2xl bg-cream-100/90 hover:bg-cream-200/80 border border-cream-200 transition-all cursor-pointer flex items-center gap-2.5';
                card.style.setProperty('--i', idx);
                card.innerHTML = `
                    <div class="relative flex-shrink-0 w-12 h-12 rounded-xl overflow-hidden bg-cream-200 border border-cream-300/50 flex items-center justify-center">
                        <div class="runner-ph absolute inset-0 shimmer-bg flex items-center justify-center text-sm">${sp.icon}</div>
                        <img class="runner-img hidden w-full h-full object-cover" alt="${escapeHtml(item.breed.ru)}" referrerpolicy="no-referrer">
                    </div>
                    <div class="min-w-0 flex-1">
                        <p class="text-xs font-bold text-espresso-900 truncate">#${idx + 1} ${escapeHtml(item.breed.ru)}</p>
                        <p class="text-[11px] text-espresso-700 truncate">${escapeHtml(item.breed.archetype)}</p>
                    </div>
                    <span class="flex-shrink-0 px-2 py-0.5 rounded-lg bg-white text-terracotta-600 text-xs font-bold border border-cream-200">${item.percent} %</span>
                `;
                card.addEventListener('click', () => openBreedCard(item.breed, item.percent, true));
                runnerUpsList.appendChild(card);

                const imgEl = card.querySelector('.runner-img');
                const phEl = card.querySelector('.runner-ph');
                const staticUrl = sp.photoUrls && sp.photoUrls[item.breed.id];
                const showRunnerThumb = (url) => {
                    if (!url) { phEl.classList.remove('shimmer-bg'); phEl.textContent = sp.icon; return; }
                    imgEl.onload = () => { imgEl.classList.remove('opacity-0'); imgEl.classList.add('opacity-100'); phEl.classList.add('hidden'); };
                    imgEl.onerror = () => { phEl.classList.remove('shimmer-bg'); phEl.textContent = sp.icon; };
                    imgEl.src = url;
                };
                if (staticUrl) {
                    showRunnerThumb(proxiedUrl(staticUrl, 160));
                } else {
                    fetchWikiThrottled(item.breed.wiki).then(u => showRunnerThumb(u ? proxiedUrl(u, 160) : null));
                }
            });
        } else {
            runnerUpsSection.classList.add('hidden');
        }

        traitsContainer.innerHTML = sp.traitKeys.map(k => `
            <div>
                <div class="flex justify-between text-xs font-semibold text-espresso-800 mb-1">
                    <span>${escapeHtml(sp.traitLabels[k])}</span>
                    <span id="val-${k}">0 %</span>
                </div>
                ${state.userVec ? `<div class="text-[11px] text-espresso-700/70 mb-1">твой ответ: ${state.userVec[k]} %</div>` : ''}
                <div class="w-full h-2.5 bg-cream-200/80 rounded-full overflow-hidden">
                    <div id="bar-${k}" class="trait-fill h-full rounded-full" style="width: 0%; background: ${sp.traitColors[k]}"></div>
                </div>
            </div>
        `).join('');

        showScreen(screenResult);

        setTimeout(() => {
            sp.traitKeys.forEach((k, i) => {
                const val = breed.traits[sp.traitKeys.indexOf(k)];
                const valEl = document.getElementById(`val-${k}`);
                const barEl = document.getElementById(`bar-${k}`);
                if (!valEl || !barEl) return;
                barEl.style.width = `${val}%`;
                countUp(valEl, val, ' %', i * 70);
            });
        }, 90);

        loadBreedPhotos(breed);
    }

    function buildWhyYou(breed, userVec) {
        const sp = getSp();
        const keys = sp.traitKeys;
        const sorted = [...keys].sort((a, b) => breed.traits[keys.indexOf(b)] - breed.traits[keys.indexOf(a)]);
        const top = sorted[0], second = sorted[1], low = sorted[sorted.length - 1];
        const label = (k) => sp.traitLabels[k].toLowerCase();
        let text = `${breed.archetype}: у ${getNoun()} особенно выражены ${label(top)} (${breed.traits[keys.indexOf(top)]} %) и ${label(second)} (${breed.traits[keys.indexOf(second)]} %), а ${label(low)} — наименьшая из шкал (${breed.traits[keys.indexOf(low)]} %).`;
        if (userVec) {
            text += ` По твоим ответам «${label(top)}» — ${userVec[top]} %, «${label(second)}» — ${userVec[second]} %: это точки максимального совпадения. Совпадение считается по ответам на все вопросы сразу, поэтому результат не сводится к одной черте.`;
        } else {
            text += ' Совпадение считается по ответам на все вопросы сразу, поэтому результат не сводится к одной черте.';
        }
        return text;
    }

    function buildCareTips(breed) {
        const sp = getSp();
        const t = {};
        sp.traitKeys.forEach((k, i) => { t[k] = breed.traits[i]; });
        const tips = [];
        const add = (cond, text) => { if (cond) tips.push(text); };

        if (state.speciesId === 'cats') {
            add(t.energy >= 70, 'Нужны ежедневные активные игры и пространство для движения: без нагрузки скука быстро переходит в разрушительное поведение.');
            add(t.energy <= 35, 'Достаточно коротких спокойных игр: главное — предсказуемый ритм, мягкая лежанка и отсутствие суеты.');
            add(t.social >= 70, 'Плохо переносит одиночество: важно, чтобы кто-то был дома большую часть дня.');
            add(t.social <= 40, 'Комфортно при уединении: навязанный контакт и шумные компании скорее вызывают стресс.');
            add(t.vocal >= 70, 'Будь готов к частым и громким «разговорам» — это нормальная часть общения.');
            add(t.affection >= 70, 'Нужен тактильный контакт: объятия, совместный сон и ласка по настроению.');
            add(t.curiosity >= 70, 'Нужны новые игрушки, головоломки и вертикальные маршруты — иначе энергия уйдёт в интерьер.');
            add(t.independence >= 70, 'Важно уважать личные границы: не заставляй сидеть на руках и не тискай.');
        } else if (state.speciesId === 'dogs') {
            add(t.energy >= 75, 'Нужны долгие прогулки и бег: без нагрузки энергия уходит в лай и разрушение.');
            add(t.energy <= 40, 'Достаточно коротких спокойных прогулок и игр дома.');
            add(t.social >= 75, 'Плохо переносит одиночество: важна компания человека или собака-компаньон.');
            add(t.social <= 45, 'Настороженно к чужим: нужна ранняя социализация и спокойные знакомства.');
            add(t.train >= 75, 'Нужны регулярные тренировки и задачи: без них обучаемость падает, а избыток энергии уходит в разрушительное поведение.');
            add(t.train <= 50, 'Обучение лучше строить короткими сессиями и только через поощрение.');
            add(t.affection >= 75, 'Нужен контакт с семьёй: совместный отдых, объятия и внимание.');
            add(t.confidence <= 45, 'Нужны предсказуемая среда и мягкая социализация: стресс усиливает тревожность.');
            add(t.independence >= 70, 'Самостоятельность — не недостаток, но правила и границы должны быть ясными.');
        } else if (state.speciesId === 'horses') {
            add(t.excitability >= 70, 'Нужен регулярный выход энергии и предсказуемый распорядок: без работы возбудимость растёт.');
            add(t.anxiousness >= 70, 'Важна спокойная обстановка и постепенное знакомство с новым.');
            add(t.sociability >= 75, 'Плохо переносит одиночество: нужна компания сородичей или постоянный контакт.');
            add(t.dominance >= 70, 'Нужны ясные правила и последовательное обращение.');
            add(t.protection >= 70, 'Выраженная защитная реакция требует контроля и ранней социализации.');
            add(t.inquisitiveness >= 70, 'Нужны новые задачи и обогащение среды: без них скука переходит в нежелательное поведение.');
        } else if (state.speciesId === 'rabbits') {
            add(t.activity >= 65, 'Нужно пространство и ежедневный выгул: без движения слабеет здоровье.');
            add(t.sociability >= 70, 'Лучше жить парой или получать много общения.');
            add(t.affection >= 70, 'Любит контакт, но брать на руки нужно аккуратно и низко.');
            add(t.boldness <= 45, 'Нужны укрытия и спокойная обстановка: резкие звуки — источник стресса.');
            add(t.curiosity >= 70, 'Нужны игрушки и периодическая перестановка укрытий.');
            add(t.independence >= 65, 'Не навязывай контакт: дай кролику самому прийти.');
        } else if (state.speciesId === 'parrots') {
            add(t.vocal >= 80, 'Будь готов к громким крикам — это нормальная часть общения.');
            add(t.prosociality >= 80, 'Нужен ежедневный контакт и компания.');
            add(t.train >= 75, 'Нужны регулярные обучающие сессии и головоломки.');
            add(t.playfulness >= 75, 'Нужны игрушки и регулярное обновление среды.');
            add(t.calm <= 45, 'Чувствителен к стрессу: важен стабильный распорядок и укрытие.');
            add(t.confidence <= 50, 'Нужны спокойные знакомства и предсказуемая обстановка.');
        }
        if (tips.length < 2) tips.push('Лучше всего характер раскрывается при стабильном распорядке, регулярном общении и предсказуемых правилах.');
        return tips.slice(0, 3);
    }

    function buildScience(breed, matchPercent) {
        const sp = getSp();
        const keys = sp.traitKeys;
        const sorted = [...keys].sort((a, b) => breed.traits[keys.indexOf(b)] - breed.traits[keys.indexOf(a)]);
        const label = (k) => sp.traitLabels[k].toLowerCase();
        const items = [];
        if (matchPercent !== null) {
            items.push(`Совпадение ${matchPercent} % — насколько твои ответы похожи на то, как ответил бы профиль ${getNoun()} на те же вопросы. Это не вероятность и не доля ${getNoun()}.`);
        }
        items.push(`Профиль ${getNoun()}: выше всего ${label(sorted[0])} (${breed.traits[keys.indexOf(sorted[0])]} %) и ${label(sorted[1])} (${breed.traits[keys.indexOf(sorted[1])]} %), ниже всего ${label(sorted[sorted.length - 1])} (${breed.traits[keys.indexOf(sorted[sorted.length - 1])]} %).`);
        if (sp.scienceIntro) items.push(sp.scienceIntro);
        if (sp.scienceSecond) items.push(sp.scienceSecond);
        (breed.facts || []).forEach(f => items.push(f));
        if (sp.scienceOutro) items.push(sp.scienceOutro);
        return items;
    }

    // =========================================================================
    // 6. ФОТО
    // =========================================================================
    const EXCLUDE_URL_RE = /(\.svg(\?|$)|map|range|flag|logo|icon|diagram|chart|coat_of_arms|locator|distribution|skeleton|anatomy)/i;
    const VALID_IMG_EXT_RE = /\.(jpe?g|png|webp)(\?|$)/i;
    const wikiPhotoCache = new Map();
    const WIKI_CONCURRENCY = 3;
    let wikiActive = 0;
    const wikiWaiters = [];

    async function fetchJsonWithTimeout(url, timeoutMs = 8000) {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), timeoutMs);
        try {
            const res = await fetch(url, { signal: controller.signal });
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return await res.json();
        } finally { clearTimeout(timer); }
    }

    async function fetchWikiThrottled(title) {
        if (!title) return null;
        if (wikiPhotoCache.has(title)) return wikiPhotoCache.get(title);
        if (wikiActive < WIKI_CONCURRENCY) {
            wikiActive++;
        } else {
            await new Promise(res => wikiWaiters.push(res));
            wikiActive++;
        }
        try {
            return await fetchExactWikiPhoto(title);
        } finally {
            if (wikiWaiters.length) wikiWaiters.shift()();
            else wikiActive--;
        }
    }

    async function fetchExactWikiPhoto(title) {
        if (!title) return null;
        if (wikiPhotoCache.has(title)) return wikiPhotoCache.get(title);
        let ok = null;
        try {
            const apiUrl = 'https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*' +
                '&prop=pageimages&piprop=thumbnail&pithumbsize=1200&redirects=1' +
                '&titles=' + encodeURIComponent(title);
            const data = await fetchJsonWithTimeout(apiUrl, 7000);
            const pages = data && data.query && data.query.pages ? data.query.pages : {};
            const page = Object.values(pages)[0];
            const url = page && page.thumbnail ? page.thumbnail.source : null;
            if (url && VALID_IMG_EXT_RE.test(url) && !EXCLUDE_URL_RE.test(url)) ok = url;
        } catch (e) { ok = null; }

        if (!ok) {
            try {
                const restUrl = 'https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(title.replace(/ /g, '_'));
                const data = await fetchJsonWithTimeout(restUrl, 6000);
                const url = data && data.thumbnail ? data.thumbnail.source : null;
                if (url && VALID_IMG_EXT_RE.test(url) && !EXCLUDE_URL_RE.test(url)) ok = url;
            } catch (e) { ok = null; }
        }
        wikiPhotoCache.set(title, ok);
        return ok;
    }

    function applyLoadedPhoto(url, imgEl, corsOk, loadId) {
        if (loadId !== state.photoLoadId) return;
        state.photoShown = true;
        state.photoImage = imgEl;
        state.photoCorsOk = corsOk;
        breedPhoto.src = url;
        breedPhoto.classList.remove('hidden');
        photoSkeleton.classList.add('hidden');
        photoError.classList.add('hidden');
        btnDownload.disabled = false;
    }

    function showPhotoError() {
        state.photoShown = false;
        photoSkeleton.classList.add('hidden');
        breedPhoto.classList.add('hidden');
        photoError.classList.remove('hidden');
        btnDownload.disabled = true;
    }

    function showPhotoAtIndex(index, loadId) {
        if (loadId !== state.photoLoadId) return;
        const url = state.photos[index];
        if (!url) { showPhotoError(); return; }

        photoError.classList.add('hidden');
        photoSkeleton.classList.remove('hidden');
        breedPhoto.classList.add('hidden');
        btnDownload.disabled = true;

        const failOver = () => {
            if (loadId !== state.photoLoadId) return;
            state.photos.splice(index, 1);
            if (state.photos.length > 0) {
                state.photoIndex = index % state.photos.length;
                showPhotoAtIndex(state.photoIndex, loadId);
            } else {
                showPhotoError();
            }
        };

        // Основной показ идёт через прокси-ресайз: он отдаёт CORS-заголовок
        // и не упирается в rate limit исходного CDN. Если прокси не ответил —
        // показываем оригинал напрямую.
        const displayUrl = proxiedUrl(url, 1200);
        const corsImg = new Image();
        corsImg.crossOrigin = 'anonymous';
        corsImg.referrerPolicy = 'no-referrer';
        corsImg.onload = () => applyLoadedPhoto(displayUrl, corsImg, true, loadId);
        corsImg.onerror = () => {
            if (loadId !== state.photoLoadId) return;
            const plainImg = new Image();
            plainImg.referrerPolicy = 'no-referrer';
            plainImg.onload = () => applyLoadedPhoto(displayUrl, plainImg, false, loadId);
            plainImg.onerror = () => {
                const orig = new Image();
                orig.referrerPolicy = 'no-referrer';
                orig.onload = () => applyLoadedPhoto(url, orig, false, loadId);
                orig.onerror = failOver;
                orig.src = url;
            };
            plainImg.src = displayUrl;
        };
        corsImg.src = displayUrl;
    }

    async function loadBreedPhotos(breed) {
        const loadId = ++state.photoLoadId;
        state.photos = [];
        state.photoIndex = 0;
        state.photoShown = false;

        photoError.classList.add('hidden');
        breedPhoto.classList.add('hidden');
        photoSkeleton.classList.remove('hidden');
        btnDownload.disabled = true;
        btnNextPhoto.disabled = true;
        btnNextPhotoText.textContent = 'Загружаем фото…';

        const sp = getSp();
        const staticUrl = sp.photoUrls && sp.photoUrls[breed.id];
        if (staticUrl) {
            state.photos = [staticUrl];
            showPhotoAtIndex(0, loadId);
        }

        const wikiUrl = await fetchWikiThrottled(breed.wiki);
        if (loadId !== state.photoLoadId) return;
        if (wikiUrl && !state.photos.includes(wikiUrl)) state.photos.push(wikiUrl);

        if (state.photos.length === 0) {
            showPhotoError();
            btnNextPhotoText.textContent = 'Другое фото';
            return;
        }
        if (!state.photoShown) showPhotoAtIndex(0, loadId);

        if (state.photos.length > 1) {
            btnNextPhoto.disabled = false;
            btnNextPhotoText.textContent = 'Другое фото';
        } else {
            btnNextPhoto.disabled = true;
            btnNextPhotoText.textContent = 'Одно фото';
        }
    }

    // =========================================================================
    // 7. ЭКСПОРТ PNG И ШАРИНГ
    // =========================================================================
    // Прокси-ресайз: экономит трафик на миниатюрах и отдаёт CORS-заголовок,
    // без которого нельзя нарисовать фото на canvas для PNG-карточки.
    function proxiedUrl(url, width) {
        if (!url) return url;
        try {
            const u = new URL(url);
            if (/(^|\.)weserv\.nl$/i.test(u.hostname)) return url;
            return 'https://images.weserv.nl/?url=' + encodeURIComponent(u.href.replace(/^https?:\/\//, '')) + '&w=' + width;
        } catch (e) { /* не URL */ }
        return url;
    }

    function corsFriendlyUrl(url) {
        return proxiedUrl(url, 1200);
    }

    function drawCoverImage(ctx, img, x, y, w, h) {
        const imgRatio = img.naturalWidth / img.naturalHeight;
        const boxRatio = w / h;
        let sx = 0, sy = 0, sw = img.naturalWidth, sh = img.naturalHeight;
        if (imgRatio > boxRatio) { sw = img.naturalHeight * boxRatio; sx = (img.naturalWidth - sw) / 2; }
        else { sh = img.naturalWidth / boxRatio; sy = (img.naturalHeight - sh) / 2; }
        ctx.drawImage(img, sx, sy, sw, sh, x, y, w, h);
    }

    function handleDownloadCard() {
        const currentUrl = state.photos[state.photoIndex];
        if (!currentUrl || !state.activeBreed) return;
        const sp = getSp();

        const renderCard = (img) => {
            try {
                const cardW = 900, cardH = 1140;
                const c = document.createElement('canvas');
                c.width = cardW; c.height = cardH;
                const ctx = c.getContext('2d');
                ctx.fillStyle = '#FFFDF9'; ctx.fillRect(0, 0, cardW, cardH);

                const pad = 48;
                const imgW = cardW - pad * 2;
                const imgH = Math.round(imgW * 0.75);
                ctx.save();
                ctx.beginPath(); ctx.roundRect(pad, pad, imgW, imgH, 32); ctx.clip();
                if (img) {
                    drawCoverImage(ctx, img, pad, pad, imgW, imgH);
                } else {
                    const g = ctx.createLinearGradient(pad, pad, pad + imgW, pad + imgH);
                    g.addColorStop(0, '#F8E8D4');
                    g.addColorStop(1, '#F0D4B4');
                    ctx.fillStyle = g;
                    ctx.fillRect(pad, pad, imgW, imgH);
                    ctx.fillStyle = '#D9724B';
                    ctx.font = '900 120px Inter, sans-serif';
                    ctx.textAlign = 'center';
                    ctx.fillText(sp.icon, cardW / 2, pad + imgH / 2 + 40);
                }
                ctx.restore();

                let y = pad + imgH + 58;
                ctx.textAlign = 'center';
                ctx.fillStyle = '#D9724B';
                ctx.font = '700 24px Inter, sans-serif';
                const breedOrigin = (state.activeBreed.origin || '').toUpperCase();
                const topLabel = state.matchPercent !== null
                    ? `СОВПАДЕНИЕ ${state.matchPercent} %${breedOrigin ? ' • ' + breedOrigin : ''}`
                    : [((sp.groupLabels[state.activeBreed.group] || '').toUpperCase()), breedOrigin].filter(Boolean).join(' • ');
                ctx.fillText(topLabel, cardW / 2, y);

                y += 58;
                ctx.fillStyle = '#2A1F1A';
                ctx.font = '800 46px Nunito, Inter, sans-serif';
                ctx.fillText(state.activeBreed.ru, cardW / 2, y);

                y += 42;
                ctx.fillStyle = '#5C473D';
                ctx.font = '600 26px Inter, sans-serif';
                ctx.fillText(`✨ ${state.activeBreed.archetype}`, cardW / 2, y);

                y += 48;
                const colW = 360;
                const startX = [70, 470];
                sp.traitKeys.forEach((k, i) => {
                    const col = i < 3 ? 0 : 1;
                    const row = i % 3;
                    const bx = startX[col];
                    const by = y + row * 56;
                    const val = state.activeBreed.traits[i];

                    ctx.textAlign = 'left';
                    ctx.fillStyle = '#3E2F28';
                    ctx.font = '600 20px Inter, sans-serif';
                    ctx.fillText(sp.traitLabels[k], bx, by);

                    ctx.textAlign = 'right';
                    ctx.fillStyle = '#D9724B';
                    ctx.fillText(`${val} %`, bx + colW, by);

                    ctx.fillStyle = '#F0D4B4';
                    ctx.beginPath(); ctx.roundRect(bx, by + 10, colW, 12, 6); ctx.fill();

                    ctx.fillStyle = '#D9724B';
                    ctx.beginPath(); ctx.roundRect(bx, by + 10, (colW * val) / 100, 12, 6); ctx.fill();
                });

                ctx.textAlign = 'center';
                ctx.fillStyle = '#9C8578';
                ctx.font = '500 20px Inter, sans-serif';
                ctx.fillText(`Тест «${sp.title}» • ${sp.breeds.length} ${pluralUnit(sp, sp.breeds.length)}`, cardW / 2, cardH - 34);

                const dataUrl = c.toDataURL('image/png');
                const link = document.createElement('a');
                link.href = dataUrl;
                link.download = `${sp.id}-card-${state.activeBreed.id}.png`;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                showToast('Карточка PNG сохранена!', '🖼️');
            } catch (err) {
                window.open(currentUrl, '_blank', 'noopener,noreferrer');
                showToast('Фото открыто в новой вкладке', '📷');
            }
        };

        if (state.photoCorsOk && state.photoImage && state.photoImage.naturalWidth) {
            renderCard(state.photoImage);
            return;
        }
        const img = new Image();
        img.crossOrigin = 'anonymous';
        img.referrerPolicy = 'no-referrer';
        img.onload = () => renderCard(img);
        img.onerror = () => renderCard(null);
        img.src = corsFriendlyUrl(currentUrl);
    }

    function copyTextFallback(text) {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed'; ta.style.opacity = '0';
        document.body.appendChild(ta); ta.focus(); ta.select();
        let ok = false;
        try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
        document.body.removeChild(ta);
        return ok;
    }

    async function handleShare() {
        if (!state.activeBreed) return;
        const sp = getSp();
        const matchStr = state.matchPercent !== null ? ` (совпадение ${state.matchPercent} %)` : '';
        const text = `${sp.icon} Я прошёл(а) тест «${sp.title}» среди ${sp.breeds.length} ${sp.unit === 'species' ? 'видов' : 'пород'}!\n\nМой результат: ${state.activeBreed.ru}${matchStr}\n✨ ${state.activeBreed.archetype}\n🌍 ${state.activeBreed.origin}\n\n${state.activeBreed.desc}\n\nА кто ты? ${sp.icon}`;
        if (copyTextFallback(text)) showToast('Результат скопирован! Отправь другу', '📋');
        if (navigator.share) {
            try { await navigator.share({ title: sp.title, text }); } catch (e) { /* отмена */ }
        }
    }

    // =========================================================================
    // 8. КАТАЛОГ
    // =========================================================================
    function openCatalog(id) {
        if (id && SPECIES[id]) state.speciesId = id;
        const sp = getSp();
        state.filter = 'all';
        catalogSearch.value = '';
        catalogTitle.textContent = `Каталог: ${sp.nav.toLowerCase()}`;
        catalogSubtitle.textContent = sp.catalogNote
            ? `${sp.breeds.length} ${pluralUnit(sp, sp.breeds.length)} · ${sp.catalogNote}`
            : `${sp.breeds.length} ${pluralUnit(sp, sp.breeds.length)} · выбери карточку, чтобы посмотреть профиль`;
        catalogSpeciesIcon.textContent = sp.icon;
        renderCatalogFilters();
        renderCatalogGrid();
        showScreen(screenCatalog);
    }

    function renderCatalogFilters() {
        const sp = getSp();
        catalogFiltersEl.innerHTML = sp.filters.map(f => `
            <button type="button" data-filter="${f.id}" class="filter-chip flex-shrink-0 px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition-colors cursor-pointer ${state.filter === f.id ? 'bg-terracotta-500 text-white border-terracotta-500' : 'bg-cream-100 text-espresso-800 border-cream-200 hover:bg-cream-200/70'}">
                ${escapeHtml(f.id === 'all' ? `Все (${sp.breeds.length})` : f.label)}
            </button>
        `).join('');
        catalogFiltersEl.querySelectorAll('.filter-chip').forEach(btn => {
            btn.addEventListener('click', () => {
                state.filter = btn.dataset.filter;
                renderCatalogFilters();
                renderCatalogGrid();
            });
        });
    }

    function renderCatalogGrid() {
        const sp = getSp();
        const q = catalogSearch.value.trim().toLowerCase();
        const filtered = sp.breeds.filter(b => {
            const matchSearch = !q || b.ru.toLowerCase().includes(q) || b.en.toLowerCase().includes(q) || b.origin.toLowerCase().includes(q);
            if (!matchSearch) return false;
            if (state.filter === 'all') return true;
            if (state.filter === 'wild') return !!b.wild;
            return b.group === state.filter;
        });

        catalogCountBadge.textContent = `Показано: ${filtered.length}`;
        if (filtered.length === 0) {
            catalogGrid.innerHTML = `<div class="col-span-full text-center py-10 text-sm text-espresso-700">Ничего не найдено. Попробуй другой запрос ${sp.icon}</div>`;
            return;
        }

        catalogGrid.innerHTML = '';
        filtered.forEach((b, idx) => {
            const item = document.createElement('button');
            item.type = 'button';
            item.className = 'catalog-card-in text-left p-2.5 rounded-2xl bg-cream-100/75 hover:bg-cream-200/70 border border-cream-200/80 transition-all cursor-pointer flex items-center gap-3';
            item.style.setProperty('--i', Math.min(idx, 24));
            const sorted = [...sp.traitKeys].sort((x, y) => b.traits[sp.traitKeys.indexOf(y)] - b.traits[sp.traitKeys.indexOf(x)]);
            const traitLine = `${sp.traitLabels[sorted[0]]} ${b.traits[sp.traitKeys.indexOf(sorted[0])]}% · ${sp.traitLabels[sorted[1]]} ${b.traits[sp.traitKeys.indexOf(sorted[1])]}%`;
            item.innerHTML = `
                <div class="relative flex-shrink-0 w-14 h-14 rounded-xl overflow-hidden bg-cream-200 border border-cream-300/50 flex items-center justify-center">
                    <div class="thumb-ph absolute inset-0 shimmer-bg flex items-center justify-center text-base">${sp.icon}</div>
                    <img class="thumb-img w-full h-full object-cover opacity-0 transition-opacity duration-300" alt="${escapeHtml(b.ru)}" referrerpolicy="no-referrer">
                </div>
                <div class="min-w-0 flex-1">
                    <p class="text-sm font-bold text-espresso-900 truncate">${escapeHtml(b.ru)}</p>
                    <p class="text-[11px] text-espresso-700/80 truncate">${escapeHtml(b.en)}</p>
                    <p class="text-[11px] text-terracotta-600 font-medium truncate mt-0.5">${escapeHtml([sp.groupLabels[b.group] || '', b.origin].filter(Boolean).join(' • '))}</p>
                    <p class="text-[10px] text-espresso-700/60 truncate mt-0.5">${escapeHtml(traitLine)}</p>
                </div>
            `;
            item.addEventListener('click', () => { state.openedFromCatalog = true; openBreedCard(b, null, false); });
            catalogGrid.appendChild(item);

            const imgEl = item.querySelector('.thumb-img');
            const phEl = item.querySelector('.thumb-ph');
            const staticUrl = sp.photoUrls && sp.photoUrls[b.id];
            const applyThumb = (url) => {
                if (!url) { phEl.classList.remove('shimmer-bg'); phEl.textContent = sp.icon; return; }
                imgEl.dataset.fb = '0';
                imgEl.loading = 'lazy';
                imgEl.decoding = 'async';
                imgEl.onload = () => { imgEl.classList.remove('opacity-0'); imgEl.classList.add('opacity-100'); phEl.classList.add('hidden'); };
                imgEl.onerror = () => {
                    if (imgEl.dataset.fb === '0') { imgEl.dataset.fb = '1'; imgEl.src = url; return; }
                    phEl.classList.remove('shimmer-bg'); phEl.textContent = sp.icon;
                };
                imgEl.src = proxiedUrl(url, 240);
            };
            if (staticUrl) applyThumb(staticUrl);
            else applyThumb(null);
        });
    }

    // =========================================================================
    // 9. ОБРАБОТЧИКИ
    // =========================================================================
    $('btn-start') && $('btn-start').addEventListener('click', () => selectSpecies(state.speciesId));

    btnQuizBack.addEventListener('click', () => {
        if (state.currentIndex > 0) { state.currentIndex--; renderQuestion(); }
    });

    $('btn-quiz-home').addEventListener('click', () => showScreen(screenStart));

    btnNextPhoto.addEventListener('click', () => {
        if (state.photos.length <= 1) return;
        state.photoIndex = (state.photoIndex + 1) % state.photos.length;
        showPhotoAtIndex(state.photoIndex, state.photoLoadId);
    });

    btnRetryPhoto.addEventListener('click', () => {
        if (!state.activeBreed) return;
        wikiPhotoCache.delete(state.activeBreed.wiki);
        loadBreedPhotos(state.activeBreed);
    });

    btnShare.addEventListener('click', handleShare);
    btnDownload.addEventListener('click', handleDownloadCard);

    btnRestart.addEventListener('click', () => {
        startNewSession();
        showScreen(screenStart);
    });

    $('btn-change-species').addEventListener('click', () => showScreen(screenStart));
    $('btn-open-catalog-result').addEventListener('click', () => openCatalog(state.speciesId));
    $('btn-back-to-catalog').addEventListener('click', () => openCatalog(state.speciesId));
    $('btn-catalog-home').addEventListener('click', () => showScreen(screenStart));
    $('brand-home').addEventListener('click', () => showScreen(screenStart));
    let catalogSearchTimer = null;
    catalogSearch.addEventListener('input', () => {
        clearTimeout(catalogSearchTimer);
        catalogSearchTimer = setTimeout(renderCatalogGrid, 180);
    });

    function renderScienceBase() {
        const list = $('science-base-list');
        if (!list) return;
        list.innerHTML = SPECIES_IDS.map(id => {
            const sp = SPECIES[id];
            return `<div class="flex gap-2.5">
                <span class="text-lg leading-none mt-0.5">${sp.icon}</span>
                <p class="text-[11px] sm:text-xs text-espresso-800 leading-relaxed"><b class="text-espresso-900">${escapeHtml(sp.nav)}.</b> ${escapeHtml(sp.scienceShort || '')}</p>
            </div>`;
        }).join('');
    }

    // =========================================================================
    // 9.5 ДИНАМИКА: частицы, счётчики, конфетти
    // =========================================================================
    const reduceMotion = window.matchMedia
        && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const AMBIENT_GLYPHS = ['🐾', '🐈', '🐕', '🐴', '🐰', '🦜', '✨', '🌱'];

    function initAmbient() {
        const layer = $('particles');
        if (!layer || reduceMotion) return;
        layer.innerHTML = '';
        for (let i = 0; i < 18; i++) {
            const p = document.createElement('span');
            p.className = 'particle';
            p.textContent = AMBIENT_GLYPHS[i % AMBIENT_GLYPHS.length];
            p.style.left = (Math.random() * 100).toFixed(2) + '%';
            p.style.bottom = (-4 - Math.random() * 6).toFixed(1) + '%';
            p.style.fontSize = (11 + Math.random() * 13).toFixed(1) + 'px';
            p.style.animationDuration = (9 + Math.random() * 12).toFixed(1) + 's';
            p.style.animationDelay = (-Math.random() * 22).toFixed(1) + 's';
            layer.appendChild(p);
        }
    }

    // Плавный счётчик числа: совпадение в процентах и шкалы характера
    function countUp(el, to, suffix = '%', delay = 0) {
        if (!el) return;
        if (reduceMotion) { el.textContent = to + suffix; return; }
        const dur = 820;
        const start = performance.now() + delay;
        const step = (now) => {
            const t = Math.min(1, Math.max(0, (now - start) / dur));
            const eased = 1 - Math.pow(1 - t, 3);
            el.textContent = Math.round(to * eased) + suffix;
            if (t < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
    }

    // Конфетти в честь результата
    function launchConfetti() {
        const canvas = $('confetti-canvas');
        if (!canvas || reduceMotion) return;
        const ctx = canvas.getContext('2d');
        if (!ctx) return;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const vw = window.innerWidth;
        const vh = window.innerHeight;
        canvas.width = vw * dpr;
        canvas.height = vh * dpr;
        canvas.style.width = vw + 'px';
        canvas.style.height = vh + 'px';
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        const colors = ['#D9724B', '#E58A65', '#F0D4B4', '#5C473D', '#C05B36'];
        const parts = [];
        for (let i = 0; i < 90; i++) {
            parts.push({
                x: vw * (0.18 + Math.random() * 0.64),
                y: vh * 0.26 + Math.random() * 30,
                vx: (Math.random() - 0.5) * 7,
                vy: -5 - Math.random() * 8,
                size: 5 + Math.random() * 7,
                rot: Math.random() * Math.PI,
                vr: (Math.random() - 0.5) * 0.26,
                color: colors[i % colors.length],
                life: 0,
                max: 55 + Math.random() * 45
            });
        }
        const tick = () => {
            ctx.clearRect(0, 0, vw, vh);
            let alive = 0;
            parts.forEach(p => {
                p.life++;
                if (p.life > p.max) return;
                alive++;
                p.vy += 0.22;
                p.vx *= 0.994;
                p.x += p.vx;
                p.y += p.vy;
                p.rot += p.vr;
                ctx.save();
                ctx.translate(p.x, p.y);
                ctx.rotate(p.rot);
                ctx.fillStyle = p.color;
                ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.6);
                ctx.restore();
            });
            if (alive > 0) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
    }

    // =========================================================================
    // 10. ЗАПУСК
    // =========================================================================
    initAmbient();
    renderSpeciesGrid();
    renderScienceBase();
    showScreen(screenStart);
})();
