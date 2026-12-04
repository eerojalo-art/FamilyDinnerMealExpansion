"use strict";

// ---------- translations ----------

const STRINGS = {
  en: {
    "brand": "Family Dinners",
    "skip": "Skip to content",
    "nav.label": "Sections",
    "lang.label": "Language",
    "tab.week": "This week",
    "tab.progress": "Progress",
    "tab.settings": "Settings",
    "loading": "Loading…",
    "load.failed": "Couldn't load: {msg}",
    "day.mon": "Monday", "day.tue": "Tuesday", "day.wed": "Wednesday", "day.thu": "Thursday",
    "day.fri": "Friday", "day.sat": "Saturday", "day.sun": "Sunday",
    "role.anchor": "Familiar", "role.new": "New", "role.retry": "Try again",
    "rx.refused": "Refused", "rx.tolerated": "So-so", "rx.accepted": "Liked it",
    "min": "{n} min",
    "fb.title": "How did it go?",
    "fb.sub": "One tap per person. Skip anyone who didn't try it.",
    "fb.meta.first": "{day}, week {week} · first try",
    "fb.meta.n": "{day}, week {week} · try #{n}",
    "fb.save": "Save reactions",
    "toast.adopted": "🎉 {name} is now one of your regular meals!",
    "toast.retired": "{name} retired after {n} tries. It won't be suggested again.",
    "toast.trial": "Saved. {name} will come back in a couple of weeks; tastes grow with repeat tries.",
    "latest.title": "Saved plan · week {week}",
    "draft.title": "Your week {week} plan",
    "draft.ahead": "Plan ahead · week {week}",
    "draft.sub": "Mostly familiar, with one small step. Swap anything you like.",
    "draft.save": "Save week {week} plan",
    "draft.undo": "Undo my changes",
    "draft.saved": "Week {week} saved. Enjoy your dinners!",
    "card.available": "{n} min available",
    "card.over": "⚠ {n} min, longer than you have",
    "card.pick": "Your pick",
    "card.upgrade": "Small upgrade: ",
    "card.tip": "Tip: ",
    "swap": "Swap",
    "swap.close": "Close",
    "swap.loading": "Loading options…",
    "swap.familiar": "Familiar meals",
    "swap.try_again": "Give it another go",
    "swap.new": "New ideas close to what you eat",
    "swap.none": "No other options right now.",
    "prog.title": "Variety so far",
    "prog.sub": "Saved plans compared with the meals you started with.",
    "prog.empty": "Save your first weekly plan to start tracking variety.",
    "prog.regular": "Regular meals",
    "prog.started": "started with {n}",
    "prog.distinct.1": "Different dinners, last week",
    "prog.distinct.n": "Different dinners, last {n} weeks",
    "prog.rotation_had": "your usual rotation had {n}",
    "prog.plant": "Plant or fish protein",
    "prog.grain": "Whole-grain or veg base",
    "prog.veg": "Veg servings per dinner",
    "prog.was": "was {x}",
    "trials.title": "New meals",
    "trials.caption": "Every new meal you've tried",
    "trials.meal": "Meal", "trials.status": "Status", "trials.tries": "Tries", "trials.last": "Last time",
    "status.trialing": "Still trying", "status.adopted": "✓ Regular", "status.retired": "Retired",
    "trials.of": "{n} of {max}",
    "trials.empty": "No new meals tried yet. Record reactions on the This week tab.",
    "set.title": "Settings",
    "set.saved_to": "Saved to {path}",
    "set.members": "Who's eating",
    "set.members.hint": "Names separated by commas. Used for reactions.",
    "set.country": "Country",
    "set.country.hint": "Adds traditional family meals from that country to your meals and suggestions.",
    "country.intl": "International",
    "country.FI": "Finland",
    "set.nights": "Dinner nights and cooking time",
    "set.nights.hint": "New meals go on the nights with the most time.",
    "set.minutes_for": "Minutes to cook on {day}",
    "set.min": "min",
    "set.per_week": "New meals per week",
    "set.per_week.0": "None (pause new meals)",
    "set.per_week.1": "1 new meal",
    "set.per_week.n": "{n} new meals",
    "set.per_week.hint": "One is plenty for most families. At least one night always stays familiar.",
    "set.rotation": "Meals you already make",
    "set.rotation.hint": "Pick what your family reliably eats. New ideas are chosen to be close to these.",
    "set.filter": "Filter meals…",
    "set.selected": "{n} selected",
    "set.avoid": "Never suggest",
    "set.avoid.hint": "Tags are approximate. Always check real ingredients for allergies.",
    "set.sides": "Sides everyone eats",
    "set.sides.hint": "Served alongside new meals as a safe fallback. Separate with commas.",
    "set.save": "Save settings",
    "set.saved": "Settings saved. Next week's plan is updated.",
    "err.members": "Add at least one person.",
    "err.nights": "Pick at least one dinner night.",
    "err.minutes": "Cooking minutes must be more than 0.",
    "err.rotation": "Pick at least one meal you already make.",
    "avoid.red_meat": "Red meat", "avoid.poultry": "Poultry", "avoid.fish": "Fish",
    "avoid.legumes": "Beans & lentils", "avoid.tofu": "Tofu", "avoid.eggs": "Egg-based meals",
    "avoid.dairy": "Dairy", "avoid.gluten": "Gluten", "avoid.egg": "Any egg",
    "avoid.peanut": "Peanut", "avoid.soy": "Soy",
    "custom.title": "Your own meals",
    "custom.sub": "Add family favourites or new ideas. New ideas are suggested once they're close to a meal you already make.",
    "custom.empty": "No meals of your own yet.",
    "custom.add": "Add your own meal",
    "custom.new_title": "New meal",
    "custom.edit_title": "Edit meal",
    "custom.name_fi": "Name in Finnish",
    "custom.name_en": "Name in English",
    "custom.names_hint": "Fill in at least one. If one is empty, the other name is shown in both languages.",
    "custom.minutes": "Cooking time (min)",
    "custom.protein": "Main protein",
    "custom.carb": "Side or base",
    "custom.format": "Type of dish",
    "custom.flavor": "Flavour",
    "custom.veg": "Vegetable servings per portion",
    "custom.choose": "Choose…",
    "custom.decon": "Can be served build-your-own (components separately)",
    "custom.tags": "Contains",
    "custom.in_rotation": "We already make this (add to regular meals)",
    "custom.in_rotation.hint": "Leave unticked for a new idea. It's suggested when it resembles a meal you already make.",
    "custom.save": "Save meal",
    "custom.cancel": "Cancel",
    "custom.edit": "Edit",
    "custom.delete": "Delete",
    "custom.confirm_delete": "Delete {name}?",
    "custom.saved": "{name} saved.",
    "custom.deleted": "{name} deleted.",
    "custom.regular": "Regular",
    "custom.idea": "New idea",
    "err.custom_name": "Give the meal a name.",
    "err.custom_minutes": "Cooking time must be 1–600 minutes.",
    "err.custom_choose": "Choose the protein, side, type of dish and flavour.",
    "opt.protein.red_meat": "Red meat (beef, pork, sausage)", "opt.protein.poultry": "Poultry (chicken, turkey)",
    "opt.protein.fish": "Fish", "opt.protein.legumes": "Beans, lentils or peas", "opt.protein.tofu": "Tofu",
    "opt.protein.eggs": "Eggs", "opt.protein.dairy": "Cheese or dairy",
    "opt.carb.refined": "White pasta, rice or bread", "opt.carb.whole_grain": "Whole grain",
    "opt.carb.starchy_veg": "Potato or root vegetables", "opt.carb.none": "No side",
    "opt.format.soup": "Soup", "opt.format.casserole": "Casserole / bake",
    "opt.format.plate": "Meat or fish, sauce and potatoes", "opt.format.pasta": "Pasta", "opt.format.pizza": "Pizza",
    "opt.format.tacos": "Tacos or wraps", "opt.format.bowl": "Rice or noodle bowl", "opt.format.finger_food": "Finger food",
    "opt.format.sandwich": "Burger or sandwich", "opt.format.sheet_pan": "Sheet-pan or oven dish",
    "opt.format.breakfast": "Pancakes or egg dish",
    "opt.flavor.homestyle": "Homestyle", "opt.flavor.creamy": "Creamy", "opt.flavor.tomato": "Tomato",
    "opt.flavor.cheesy": "Cheesy", "opt.flavor.tex_mex": "Tex-Mex", "opt.flavor.soy_ginger": "Soy and ginger",
    "opt.flavor.mild_curry": "Mild curry", "opt.flavor.crispy": "Crispy", "opt.flavor.herby": "Herby",
    "opt.flavor.grilled": "Grilled", "opt.flavor.sweet": "Sweet",
    "tag.gluten": "Gluten", "tag.dairy": "Dairy", "tag.egg": "Egg", "tag.peanut": "Peanut", "tag.fish": "Fish", "tag.soy": "Soy",
  },
  fi: {
    "brand": "Perheen päivälliset",
    "skip": "Siirry sisältöön",
    "nav.label": "Osiot",
    "lang.label": "Kieli",
    "tab.week": "Tämä viikko",
    "tab.progress": "Edistyminen",
    "tab.settings": "Asetukset",
    "loading": "Ladataan…",
    "load.failed": "Lataus epäonnistui: {msg}",
    "day.mon": "Maanantai", "day.tue": "Tiistai", "day.wed": "Keskiviikko", "day.thu": "Torstai",
    "day.fri": "Perjantai", "day.sat": "Lauantai", "day.sun": "Sunnuntai",
    "role.anchor": "Tuttu", "role.new": "Uusi", "role.retry": "Uudestaan",
    "rx.refused": "Ei maistunut", "rx.tolerated": "Menetteli", "rx.accepted": "Maistui",
    "min": "{n} min",
    "fb.title": "Miten meni?",
    "fb.sub": "Yksi napautus per henkilö. Ohita ne, jotka eivät maistaneet.",
    "fb.meta.first": "{day}, viikko {week} · ensimmäinen maistelu",
    "fb.meta.n": "{day}, viikko {week} · {n}. maistelukerta",
    "fb.save": "Tallenna reaktiot",
    "toast.adopted": "🎉 {name} on nyt yksi vakioruoistanne!",
    "toast.retired": "{name} jätetään pois {n} maistelukerran jälkeen. Sitä ei enää ehdoteta.",
    "toast.trial": "Tallennettu. {name} palaa listalle parin viikon päästä, sillä makuihin tottuu toistamalla.",
    "latest.title": "Tallennettu suunnitelma · viikko {week}",
    "draft.title": "Viikon {week} suunnitelma",
    "draft.ahead": "Suunnittele etukäteen · viikko {week}",
    "draft.sub": "Enimmäkseen tuttua ja yksi pieni uusi askel. Voit vaihtaa minkä tahansa ruoan.",
    "draft.save": "Tallenna viikon {week} suunnitelma",
    "draft.undo": "Peru muutokset",
    "draft.saved": "Viikko {week} tallennettu. Hyvää ruokahalua!",
    "card.available": "aikaa {n} min",
    "card.over": "⚠ {n} min, enemmän kuin aikaa on",
    "card.pick": "Oma valinta",
    "card.upgrade": "Pieni parannus: ",
    "card.tip": "Vinkki: ",
    "swap": "Vaihda",
    "swap.close": "Sulje",
    "swap.loading": "Ladataan vaihtoehtoja…",
    "swap.familiar": "Tutut ruoat",
    "swap.try_again": "Kokeile uudelleen",
    "swap.new": "Uusia ideoita tuttujen ruokien pohjalta",
    "swap.none": "Ei muita vaihtoehtoja juuri nyt.",
    "prog.title": "Monipuolisuus tähän mennessä",
    "prog.sub": "Tallennetut suunnitelmat verrattuna aloitusruokiin.",
    "prog.empty": "Tallenna ensimmäinen viikkosuunnitelma, niin seuranta alkaa.",
    "prog.regular": "Vakioruoat",
    "prog.started": "aluksi {n}",
    "prog.distinct.1": "Eri ruokia viime viikolla",
    "prog.distinct.n": "Eri ruokia, viimeiset {n} viikkoa",
    "prog.rotation_had": "tavallisessa kierrossa oli {n}",
    "prog.plant": "Kasvi- tai kalaproteiini",
    "prog.grain": "Täysjyvä- tai kasvispohja",
    "prog.veg": "Kasvisannoksia aterialla",
    "prog.was": "aiemmin {x}",
    "trials.title": "Uudet ruoat",
    "trials.caption": "Kaikki kokeillut uudet ruoat",
    "trials.meal": "Ruoka", "trials.status": "Tila", "trials.tries": "Kerrat", "trials.last": "Viimeksi",
    "status.trialing": "Kokeillaan vielä", "status.adopted": "✓ Vakioruoka", "status.retired": "Jätetty pois",
    "trials.of": "{n}/{max}",
    "trials.empty": "Uusia ruokia ei ole vielä kokeiltu. Kirjaa reaktiot Tämä viikko -välilehdellä.",
    "set.title": "Asetukset",
    "set.saved_to": "Tallennetaan tiedostoon {path}",
    "set.members": "Ruokailijat",
    "set.members.hint": "Nimet pilkuilla erotettuina. Käytetään reaktioiden kirjaamiseen.",
    "set.country": "Maa",
    "set.country.hint": "Lisää maan perinteisiä perheruokia ruokalistaan ja ehdotuksiin.",
    "country.intl": "Kansainvälinen",
    "country.FI": "Suomi",
    "set.nights": "Ruokaillat ja valmistusaika",
    "set.nights.hint": "Uudet ruoat sijoitetaan iltoihin, joina aikaa on eniten.",
    "set.minutes_for": "Valmistusaika minuutteina: {day}",
    "set.min": "min",
    "set.per_week": "Uusia ruokia viikossa",
    "set.per_week.0": "Ei yhtään (tauko)",
    "set.per_week.1": "1 uusi ruoka",
    "set.per_week.n": "{n} uutta ruokaa",
    "set.per_week.hint": "Yksi riittää useimmille perheille. Vähintään yksi ilta on aina tuttua ruokaa.",
    "set.rotation": "Ruoat, joita teette jo",
    "set.rotation.hint": "Valitse ruoat, jotka perheellenne maistuvat. Uudet ideat valitaan näiden pohjalta.",
    "set.filter": "Suodata ruokia…",
    "set.selected": "{n} valittu",
    "set.avoid": "Älä koskaan ehdota",
    "set.avoid.hint": "Merkinnät ovat suuntaa antavia. Tarkista allergioiden vuoksi aina todelliset ainesosat.",
    "set.sides": "Lisukkeet, jotka maistuvat kaikille",
    "set.sides.hint": "Tarjotaan uusien ruokien rinnalla varmana vaihtoehtona. Erota pilkuilla.",
    "set.save": "Tallenna asetukset",
    "set.saved": "Asetukset tallennettu. Ensi viikon suunnitelma päivitettiin.",
    "err.members": "Lisää vähintään yksi henkilö.",
    "err.nights": "Valitse vähintään yksi ilta.",
    "err.minutes": "Valmistusajan on oltava yli 0 minuuttia.",
    "err.rotation": "Valitse vähintään yksi ruoka, jota teette jo.",
    "avoid.red_meat": "Punainen liha", "avoid.poultry": "Siipikarja", "avoid.fish": "Kala",
    "avoid.legumes": "Pavut ja linssit", "avoid.tofu": "Tofu", "avoid.eggs": "Kananmunaruoat",
    "avoid.dairy": "Maitotuotteet", "avoid.gluten": "Gluteeni", "avoid.egg": "Kaikki kananmuna",
    "avoid.peanut": "Maapähkinä", "avoid.soy": "Soija",
    "custom.title": "Omat ruoat",
    "custom.sub": "Lisää perheen suosikkeja tai uusia ideoita. Uusia ideoita ehdotetaan, kun ne muistuttavat jotain tuttua ruokaanne.",
    "custom.empty": "Omia ruokia ei vielä ole.",
    "custom.add": "Lisää oma ruoka",
    "custom.new_title": "Uusi ruoka",
    "custom.edit_title": "Muokkaa ruokaa",
    "custom.name_fi": "Nimi suomeksi",
    "custom.name_en": "Nimi englanniksi",
    "custom.names_hint": "Täytä vähintään toinen. Jos toinen jää tyhjäksi, molemmilla kielillä näytetään sama nimi.",
    "custom.minutes": "Valmistusaika (min)",
    "custom.protein": "Pääproteiini",
    "custom.carb": "Lisuke",
    "custom.format": "Ruokatyyppi",
    "custom.flavor": "Maku",
    "custom.veg": "Kasvisannoksia annoksessa",
    "custom.choose": "Valitse…",
    "custom.decon": "Voidaan tarjota kokoa itse -tyylillä (ainekset erikseen)",
    "custom.tags": "Sisältää",
    "custom.in_rotation": "Teemme tätä jo (lisää vakioruokiin)",
    "custom.in_rotation.hint": "Jätä ruksi pois, jos kyse on uudesta ideasta. Sitä ehdotetaan, kun se muistuttaa jotain tuttua ruokaanne.",
    "custom.save": "Tallenna ruoka",
    "custom.cancel": "Peruuta",
    "custom.edit": "Muokkaa",
    "custom.delete": "Poista",
    "custom.confirm_delete": "Poistetaanko {name}?",
    "custom.saved": "{name} tallennettu.",
    "custom.deleted": "{name} poistettu.",
    "custom.regular": "Vakioruoka",
    "custom.idea": "Uusi idea",
    "err.custom_name": "Anna ruoalle nimi.",
    "err.custom_minutes": "Valmistusajan on oltava 1–600 minuuttia.",
    "err.custom_choose": "Valitse proteiini, lisuke, ruokatyyppi ja maku.",
    "opt.protein.red_meat": "Punainen liha (nauta, sika, makkara)", "opt.protein.poultry": "Siipikarja (kana, kalkkuna)",
    "opt.protein.fish": "Kala", "opt.protein.legumes": "Pavut, linssit tai herneet", "opt.protein.tofu": "Tofu",
    "opt.protein.eggs": "Kananmuna", "opt.protein.dairy": "Juusto tai maitotuote",
    "opt.carb.refined": "Valkoinen pasta, riisi tai leipä", "opt.carb.whole_grain": "Täysjyvä",
    "opt.carb.starchy_veg": "Peruna tai juurekset", "opt.carb.none": "Ei lisuketta",
    "opt.format.soup": "Keitto", "opt.format.casserole": "Laatikkoruoka",
    "opt.format.plate": "Liha tai kala, kastike ja perunat", "opt.format.pasta": "Pasta", "opt.format.pizza": "Pizza",
    "opt.format.tacos": "Tacot tai tortillat", "opt.format.bowl": "Riisi- tai nuudelikulho", "opt.format.finger_food": "Sormiruoka",
    "opt.format.sandwich": "Burgeri tai leipä", "opt.format.sheet_pan": "Pelti- tai uuniruoka",
    "opt.format.breakfast": "Letut tai munaruoka",
    "opt.flavor.homestyle": "Kotiruoka", "opt.flavor.creamy": "Kermainen", "opt.flavor.tomato": "Tomaattinen",
    "opt.flavor.cheesy": "Juustoinen", "opt.flavor.tex_mex": "Tex-Mex", "opt.flavor.soy_ginger": "Soija ja inkivääri",
    "opt.flavor.mild_curry": "Mieto curry", "opt.flavor.crispy": "Rapea", "opt.flavor.herby": "Yrttinen",
    "opt.flavor.grilled": "Grillattu", "opt.flavor.sweet": "Makea",
    "tag.gluten": "Gluteeni", "tag.dairy": "Maito", "tag.egg": "Kananmuna", "tag.peanut": "Maapähkinä", "tag.fish": "Kala", "tag.soy": "Soija",
  },
};

const LANG_KEY = "mealexpansion.lang";

function initialLang() {
  try {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved && STRINGS[saved]) return saved;
  } catch { /* storage unavailable */ }
  return (navigator.language || "").toLowerCase().startsWith("fi") ? "fi" : "en";
}

let lang = initialLang();

function T(key, vars = {}) {
  const s = STRINGS[lang][key] ?? STRINGS.en[key] ?? key;
  return s.replace(/\{(\w+)\}/g, (_, k) => (k in vars ? String(vars[k]) : `{${k}}`));
}

// ---------- helpers ----------

const WEEK_ORDER = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
const REACTION_EMOJI = { refused: "👎", tolerated: "😐", accepted: "👍" };

const dayName = (n) => (WEEK_ORDER.includes(n) ? T(`day.${n}`) : n.charAt(0).toUpperCase() + n.slice(1));
const pct = (x) => `${Math.round(x * 100)}%`;
const fmtNum = (x) => x.toLocaleString(lang === "fi" ? "fi-FI" : "en-US", { minimumFractionDigits: 1, maximumFractionDigits: 1 });

/** Tiny DOM builder. Text is always set via textContent, never innerHTML. */
function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === false || v == null) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "dataset") Object.assign(el.dataset, v);
    else if (v === true) el.setAttribute(k, "");
    else el.setAttribute(k, v);
  }
  for (const c of children.flat()) {
    if (c == null || c === false) continue;
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return el;
}

async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  const res = await fetch(path, opts);
  let data = {};
  try { data = await res.json(); } catch { /* non-JSON error */ }
  if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
  return data;
}

let toastTimer;
function toast(message, isError = false) {
  const el = document.getElementById("toast");
  el.textContent = message;
  el.classList.toggle("error", isError);
  el.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove("show"), isError ? 7000 : 4500);
}

const badge = (role) => h("span", { class: `badge ${role}` }, T(`role.${role}`));

// ---------- state ----------

let state = null;
let draft = [];       // working copy of next week's plan
let draftEdited = false;
let activeTab = "week";

async function refresh({ keepDraft = false } = {}) {
  state = await api(`/api/state?lang=${lang}`);
  if (!keepDraft || !draftEdited) {
    draft = state.draft.map((d) => ({ ...d }));
    draftEdited = false;
  }
  document.getElementById("loading").hidden = true;
  render();
}

function render() {
  renderWeek();
  renderProgress();
  renderSettings();
  showTab(activeTab, false);
}

function showTab(name, focus = true) {
  activeTab = name;
  for (const btn of document.querySelectorAll(".tab")) {
    if (btn.dataset.tab === name) btn.setAttribute("aria-current", "page");
    else btn.removeAttribute("aria-current");
  }
  for (const panel of document.querySelectorAll(".tab-panel")) {
    panel.hidden = panel.id !== `tab-${name}`;
  }
  if (focus) document.getElementById("main").focus();
}

function applyStaticText() {
  document.documentElement.lang = lang;
  document.title = T("brand");
  for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = T(el.dataset.i18n);
  for (const el of document.querySelectorAll("[data-i18n-label]")) el.setAttribute("aria-label", T(el.dataset.i18nLabel));
  for (const btn of document.querySelectorAll(".lang-btn")) {
    btn.setAttribute("aria-pressed", String(btn.dataset.lang === lang));
  }
}

async function setLang(next) {
  if (next === lang || !STRINGS[next]) return;
  lang = next;
  try { localStorage.setItem(LANG_KEY, lang); } catch { /* storage unavailable */ }
  applyStaticText();
  if (!state) return;
  const edited = draftEdited ? draft.map((d) => ({ ...d })) : null;
  await refresh();
  if (edited) {
    // Re-describe the user's own picks in the new language; untouched nights come from the fresh draft.
    const picks = edited.filter((d) => d.changed).map((d) => ({ night: d.night, meal_id: d.meal_id }));
    const described = picks.length ? (await api("/api/describe", { dinners: picks, lang })).dinners : [];
    const byNight = Object.fromEntries(described.map((d) => [d.night, { ...d, changed: true }]));
    draft = edited.map((d) => byNight[d.night] || state.draft.find((x) => x.night === d.night) || d);
    draftEdited = true;
    renderWeek();
  }
}

// ---------- This week ----------

function renderWeek() {
  const root = document.getElementById("tab-week");
  root.replaceChildren();
  if (state.pending_feedback.length) root.append(feedbackSection());
  if (state.latest) root.append(latestSection());
  root.append(draftSection());
}

function feedbackSection() {
  return h("section", { "aria-labelledby": "fb-title" },
    h("div", { class: "section-head" },
      h("h2", { id: "fb-title" }, T("fb.title")),
      h("p", { class: "muted small" }, T("fb.sub"))),
    h("div", { class: "stack" }, state.pending_feedback.map(feedbackCard)));
}

function feedbackCard(item) {
  const save = h("button", { type: "submit", class: "btn primary", disabled: true }, T("fb.save"));
  const meta = item.try_number === 1
    ? T("fb.meta.first", { day: dayName(item.night), week: item.week })
    : T("fb.meta.n", { day: dayName(item.night), week: item.week, n: item.try_number });
  const form = h("form", { class: "card feedback-card" },
    h("h3", {}, item.name),
    h("p", { class: "muted small" }, meta),
    state.members.map((member, i) => h("fieldset", {},
      h("legend", {}, member),
      h("div", { class: "choices" }, state.reactions.map((r) => h("label", { class: "choice" },
        h("input", { type: "radio", name: `m${i}`, value: r, dataset: { member } }),
        h("span", {}, h("span", { class: "emoji", "aria-hidden": "true" }, REACTION_EMOJI[r]),
          T(`rx.${r}`))))))),
    h("div", { class: "actions" }, save));

  form.addEventListener("change", () => {
    save.disabled = !form.querySelector("input:checked");
  });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const reactions = {};
    for (const input of form.querySelectorAll("input:checked")) reactions[input.dataset.member] = input.value;
    save.disabled = true;
    try {
      const res = await api("/api/feedback", { meal_id: item.meal_id, reactions, lang });
      if (res.status === "adopted") toast(T("toast.adopted", { name: res.name }));
      else if (res.status === "retired") toast(T("toast.retired", { name: res.name, n: res.tries }));
      else toast(T("toast.trial", { name: res.name }));
      await refresh({ keepDraft: true });
    } catch (err) {
      toast(err.message, true);
      save.disabled = false;
    }
  });
  return form;
}

function latestSection() {
  const { week, dinners } = state.latest;
  return h("section", { "aria-labelledby": "latest-title" },
    h("div", { class: "section-head" }, h("h2", { id: "latest-title" }, T("latest.title", { week }))),
    h("div", { class: "card" }, h("ul", { class: "week-list" }, dinners.map((d) =>
      h("li", {}, h("span", { class: "day" }, dayName(d.night)), h("span", {}, d.name), badge(d.role))))));
}

function draftSection() {
  const week = state.next_week;
  const save = h("button", { type: "button", class: "btn primary", onclick: saveDraft }, T("draft.save", { week }));
  const reset = draftEdited
    ? h("button", {
        type: "button", class: "btn",
        onclick: () => { draft = state.draft.map((d) => ({ ...d })); draftEdited = false; renderWeek(); },
      }, T("draft.undo"))
    : null;
  return h("section", { "aria-labelledby": "draft-title" },
    h("div", { class: "section-head" },
      h("h2", { id: "draft-title" }, T(state.latest ? "draft.ahead" : "draft.title", { week })),
      h("p", { class: "muted small" }, T("draft.sub"))),
    h("div", { class: "stack" }, draft.map((d, i) => dinnerCard(d, i))),
    h("div", { class: "actions" }, save, reset));
}

function dinnerCard(d, index) {
  const over = d.minutes_available != null && d.prep_minutes > d.minutes_available;
  const swapId = `swap-${index}`;
  const swapBtn = h("button", {
    type: "button", class: "btn small", "aria-expanded": "false", "aria-controls": swapId,
  }, T("swap"));
  const panel = h("div", { class: "swap", id: swapId, hidden: true });
  const roleClass = d.role === "new" ? "is-new" : d.role === "retry" ? "is-retry" : "";
  const card = h("article", { class: `card ${roleClass}`, "aria-label": `${dayName(d.night)}: ${d.name}` },
    h("div", { class: "dinner-head" },
      h("span", { class: "day" }, dayName(d.night)),
      h("span", { class: "muted small" }, T("card.available", { n: d.minutes_available }))),
    h("p", { class: "meal-name" }, d.name),
    h("div", { class: "meta" },
      badge(d.role),
      h("span", { class: over ? "over-time" : "" },
        over ? T("card.over", { n: d.prep_minutes }) : T("min", { n: d.prep_minutes })),
      d.changed ? h("span", { class: "changed" }, T("card.pick")) : null,
      h("span", { class: "push" }, swapBtn)),
    d.note ? h("p", { class: "note" }, h("strong", {}, T(d.role === "anchor" ? "card.upgrade" : "card.tip")), d.note) : null,
    panel);

  swapBtn.addEventListener("click", async () => {
    const open = swapBtn.getAttribute("aria-expanded") === "true";
    if (open) {
      panel.hidden = true;
      swapBtn.setAttribute("aria-expanded", "false");
      swapBtn.textContent = T("swap");
      return;
    }
    swapBtn.setAttribute("aria-expanded", "true");
    swapBtn.textContent = T("swap.close");
    panel.hidden = false;
    panel.replaceChildren(h("p", { class: "muted small" }, T("swap.loading")));
    try {
      const opts = await api(`/api/swap-options?night=${encodeURIComponent(d.night)}&lang=${lang}`);
      panel.replaceChildren(...swapGroups(opts, index));
      panel.querySelector("button")?.focus();
    } catch (err) {
      panel.replaceChildren(h("p", { class: "form-error" }, err.message));
    }
  });
  return card;
}

function swapGroups(opts, index) {
  const groups = [
    ["swap.familiar", opts.familiar],
    ["swap.try_again", opts.try_again],
    ["swap.new", opts.new],
  ];
  const current = draft[index].meal_id;
  const out = [];
  for (const [titleKey, items] of groups) {
    const choices = items.filter((o) => o.meal_id !== current);
    if (!choices.length) continue;
    out.push(h("h4", {}, T(titleKey)));
    out.push(h("ul", { class: "option-list" }, choices.map((o) => {
      const over = o.prep_minutes > o.minutes_available;
      return h("li", {}, h("button", {
        type: "button", class: "option",
        onclick: () => {
          draft[index] = { ...o, changed: true };
          draftEdited = true;
          renderWeek();
          document.querySelectorAll("#tab-week article")[index]?.querySelector("[aria-controls]")?.focus();
          toast(`${dayName(o.night)}: ${o.name}`);
        },
      },
      h("span", {}, o.name, " ", badge(o.role)),
      h("span", { class: `opt-time${over ? " over" : ""}` }, `${over ? "⚠ " : ""}${T("min", { n: o.prep_minutes })}`)));
    })));
  }
  if (!out.length) out.push(h("p", { class: "muted small" }, T("swap.none")));
  return out;
}

async function saveDraft(e) {
  const btn = e.currentTarget;
  btn.disabled = true;
  try {
    const res = await api("/api/plan", { dinners: draft.map((d) => ({ night: d.night, meal_id: d.meal_id })) });
    draftEdited = false;
    await refresh();
    toast(T("draft.saved", { week: res.week }));
    window.scrollTo({ top: 0 });
  } catch (err) {
    toast(err.message, true);
    btn.disabled = false;
  }
}

// ---------- Progress ----------

function tile(label, value, startText, direction) {
  const arrow = { up: "▲", down: "▼", same: "●" }[direction] || "";
  return h("div", { class: "card tile" },
    h("div", { class: "label" }, label),
    h("div", { class: "value" }, value),
    startText ? h("div", { class: `delta ${direction || "same"}` },
      arrow ? h("span", { "aria-hidden": "true" }, `${arrow} `) : null, startText) : null);
}

const dir = (now, then) => (now > then ? "up" : now < then ? "down" : "same");

function renderProgress() {
  const root = document.getElementById("tab-progress");
  const p = state.progress;
  const b = p.baseline;
  const r = p.recent;
  const tiles = [
    tile(T("prog.regular"), p.rotation_now, T("prog.started", { n: p.rotation_start }), dir(p.rotation_now, p.rotation_start)),
  ];
  if (r) {
    tiles.push(
      tile(p.weeks_counted === 1 ? T("prog.distinct.1") : T("prog.distinct.n", { n: p.weeks_counted }),
        r.distinct_meals, T("prog.rotation_had", { n: b.distinct_meals }), dir(r.distinct_meals, b.distinct_meals)),
      tile(T("prog.plant"), pct(r.plant_or_fish_share), T("prog.was", { x: pct(b.plant_or_fish_share) }),
        dir(r.plant_or_fish_share, b.plant_or_fish_share)),
      tile(T("prog.grain"), pct(r.whole_food_carb_share), T("prog.was", { x: pct(b.whole_food_carb_share) }),
        dir(r.whole_food_carb_share, b.whole_food_carb_share)),
      tile(T("prog.veg"), fmtNum(r.avg_veg_servings), T("prog.was", { x: fmtNum(b.avg_veg_servings) }),
        dir(r.avg_veg_servings, b.avg_veg_servings)),
    );
  }

  const trials = p.trials.length
    ? h("div", { class: "card table-scroll" }, h("table", {},
        h("caption", { class: "muted small caption" }, T("trials.caption")),
        h("thead", {}, h("tr", {},
          h("th", { scope: "col" }, T("trials.meal")), h("th", { scope: "col" }, T("trials.status")),
          h("th", { scope: "col" }, T("trials.tries")), h("th", { scope: "col" }, T("trials.last")))),
        h("tbody", {}, p.trials.map((t) => h("tr", {},
          h("td", {}, t.name),
          h("td", {}, T(`status.${t.status}`)),
          h("td", {}, t.status === "trialing" ? T("trials.of", { n: t.tries, max: state.max_exposures }) : String(t.tries)),
          h("td", {}, Object.entries(t.last_reactions).map(([m, rx]) =>
            `${m}: ${T(`rx.${rx}`)}`).join(", ") || "-"))))))
    : h("div", { class: "card empty muted" }, T("trials.empty"));

  root.replaceChildren(
    h("section", { "aria-labelledby": "prog-title" },
      h("div", { class: "section-head" },
        h("h2", { id: "prog-title" }, T("prog.title")),
        r ? h("p", { class: "muted small" }, T("prog.sub")) : null),
      r ? null : h("p", { class: "card muted mb" }, T("prog.empty")),
      h("div", { class: "tiles" }, tiles)),
    h("section", { "aria-labelledby": "trials-title" },
      h("div", { class: "section-head" }, h("h2", { id: "trials-title" }, T("trials.title"))),
      trials));
}

// ---------- Settings ----------

function renderSettings() {
  const root = document.getElementById("tab-settings");
  const s = state.settings;
  const nightMinutes = Object.fromEntries(s.nights.map((n) => [n.night, n.minutes]));
  const extraNights = s.nights.map((n) => n.night).filter((n) => !WEEK_ORDER.includes(n));
  const allNights = [...WEEK_ORDER, ...extraNights];
  const rotation = new Set(s.rotation);
  const avoid = new Set(s.avoid);
  const error = h("p", { class: "form-error", role: "alert" });

  const nightRows = allNights.map((n) => {
    const on = n in nightMinutes;
    const minutes = h("input", {
      type: "number", min: "5", max: "240", step: "5", value: String(nightMinutes[n] ?? 30),
      "aria-label": T("set.minutes_for", { day: dayName(n) }), disabled: !on, dataset: { night: n },
    });
    const toggle = h("input", { type: "checkbox", checked: on, dataset: { nightToggle: n } });
    toggle.addEventListener("change", () => { minutes.disabled = !toggle.checked; });
    return h("div", { class: "night-row" },
      h("label", { class: "check" }, toggle, dayName(n)),
      h("span", { class: "minutes" }, minutes, h("span", { class: "muted small", "aria-hidden": "true" }, T("set.min"))));
  });

  // Country
  const country = h("select", { id: "set-country" }, state.countries.map((code) =>
    h("option", { value: code, selected: code === s.country }, T(code ? `country.${code}` : "country.intl"))));

  // Meal picker (filtered by country and by text)
  const count = h("span", { class: "hint", "aria-live": "polite" });
  const mealChecks = state.catalog.map((m) => h("label", {
    class: "check", dataset: { name: m.name.toLowerCase(), countries: m.countries.join(",") },
  },
  h("input", { type: "checkbox", value: m.id, checked: rotation.has(m.id), dataset: { rotation: "1" } }),
  h("span", {}, m.name, h("span", { class: "muted small" }, ` · ${T("min", { n: m.prep_minutes })}`))));
  const picker = h("div", { class: "meal-picker", role: "group", "aria-labelledby": "rot-label" }, mealChecks);
  const filter = h("input", { type: "search", placeholder: T("set.filter"), "aria-label": T("set.filter") });
  const inCountry = (el) => !el.dataset.countries || el.dataset.countries.split(",").includes(country.value);
  const applyFilters = () => {
    const q = filter.value.trim().toLowerCase();
    for (const el of mealChecks) {
      const available = inCountry(el);
      if (!available) el.querySelector("input").checked = false;
      el.hidden = !available || (q !== "" && !el.dataset.name.includes(q));
    }
    count.textContent = T("set.selected", { n: picker.querySelectorAll("input:checked").length });
  };
  picker.addEventListener("change", applyFilters);
  filter.addEventListener("input", applyFilters);
  country.addEventListener("change", applyFilters);

  const chip = (value) => h("label", { class: "chip" },
    h("input", { type: "checkbox", value, checked: avoid.has(value), dataset: { avoid: "1" } }),
    h("span", {}, T(`avoid.${value}`)));

  const members = h("input", { type: "text", id: "set-members", value: s.members.join(", "), autocomplete: "off" });
  const sides = h("input", { type: "text", id: "set-sides", value: s.safe_sides.join(", "), autocomplete: "off" });
  const perWeek = h("select", { id: "set-per-week" }, [0, 1, 2, 3].map((n) =>
    h("option", { value: String(n), selected: n === s.new_meals_per_week },
      n === 0 ? T("set.per_week.0") : n === 1 ? T("set.per_week.1") : T("set.per_week.n", { n }))));

  const form = h("form", { class: "card", novalidate: true },
    h("div", { class: "field" },
      h("label", { for: "set-members" }, T("set.members")),
      members,
      h("span", { class: "hint" }, T("set.members.hint"))),
    h("div", { class: "field" },
      h("label", { for: "set-country" }, T("set.country")),
      country,
      h("span", { class: "hint" }, T("set.country.hint"))),
    h("fieldset", { class: "field" },
      h("legend", {}, T("set.nights")),
      h("span", { class: "hint" }, T("set.nights.hint")),
      nightRows),
    h("div", { class: "field" },
      h("label", { for: "set-per-week" }, T("set.per_week")),
      perWeek,
      h("span", { class: "hint" }, T("set.per_week.hint"))),
    h("div", { class: "field" },
      h("span", { class: "label", id: "rot-label" }, T("set.rotation")),
      h("span", { class: "hint" }, T("set.rotation.hint")),
      filter, picker, count),
    h("fieldset", { class: "field" },
      h("legend", {}, T("set.avoid")),
      h("span", { class: "hint" }, T("set.avoid.hint")),
      h("div", { class: "chips" }, [...state.avoid_options.proteins, ...state.avoid_options.tags].map(chip))),
    h("div", { class: "field" },
      h("label", { for: "set-sides" }, T("set.sides")),
      sides,
      h("span", { class: "hint" }, T("set.sides.hint"))),
    error,
    h("div", { class: "actions" }, h("button", { type: "submit", class: "btn primary" }, T("set.save"))));
  applyFilters();

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    error.textContent = "";
    const split = (v) => v.split(",").map((x) => x.trim()).filter(Boolean);
    const nights = [];
    for (const t of form.querySelectorAll("[data-night-toggle]")) {
      if (!t.checked) continue;
      const n = t.dataset.nightToggle;
      nights.push({ night: n, minutes: Number(form.querySelector(`input[data-night="${n}"]`).value) });
    }
    const body = {
      members: split(members.value),
      country: country.value,
      nights,
      new_meals_per_week: Number(perWeek.value),
      rotation: [...form.querySelectorAll("[data-rotation]:checked")].map((i) => i.value),
      avoid: [...form.querySelectorAll("[data-avoid]:checked")].map((i) => i.value),
      safe_sides: split(sides.value),
    };
    if (!body.members.length) { error.textContent = T("err.members"); return; }
    if (!nights.length) { error.textContent = T("err.nights"); return; }
    if (nights.some((n) => !(n.minutes > 0))) { error.textContent = T("err.minutes"); return; }
    if (!body.rotation.length) { error.textContent = T("err.rotation"); return; }
    try {
      await api("/api/settings", body);
      await refresh();
      toast(T("set.saved"));
    } catch (err) {
      error.textContent = err.message;
    }
  });

  root.replaceChildren(
    h("section", { "aria-labelledby": "set-title" },
      h("div", { class: "section-head" },
        h("h2", { id: "set-title" }, T("set.title")),
        h("p", { class: "muted small" }, T("set.saved_to", { path: state.path }))),
      form),
    customSection());
}

// ---------- Your own meals ----------

const customName = (m) => (lang === "fi" ? m.name_fi || m.name : m.name);

function customSection() {
  const holder = h("div", {});
  const addBtn = h("button", { type: "button", class: "btn primary" }, T("custom.add"));
  const openForm = (meal) => {
    addBtn.hidden = true;
    holder.replaceChildren(customForm(meal, () => {
      holder.replaceChildren();
      addBtn.hidden = false;
      addBtn.focus();
    }));
    holder.querySelector("input")?.focus();
  };
  addBtn.addEventListener("click", () => openForm(null));

  const remove = async (m) => {
    if (!window.confirm(T("custom.confirm_delete", { name: customName(m) }))) return;
    try {
      const res = await api("/api/custom-meal/delete", { id: m.id, lang });
      await refresh({ keepDraft: true });
      toast(T("custom.deleted", { name: res.name }));
    } catch (err) {
      toast(err.message, true);
    }
  };

  const list = state.custom_meals.length
    ? h("ul", { class: "custom-list" }, state.custom_meals.map((m) => h("li", { class: "custom-item" },
        h("div", {},
          h("div", { class: "custom-name" }, customName(m)),
          h("div", { class: "meta" },
            h("span", { class: `badge ${m.in_rotation ? "anchor" : "new"}` }, T(m.in_rotation ? "custom.regular" : "custom.idea")),
            h("span", {}, `${T("min", { n: m.prep_minutes })} · ${T(`opt.format.${m.format}`)}`))),
        h("div", { class: "custom-actions" },
          h("button", { type: "button", class: "btn small", onclick: () => openForm(m),
            "aria-label": `${T("custom.edit")}: ${customName(m)}` }, T("custom.edit")),
          h("button", { type: "button", class: "btn small danger", onclick: () => remove(m),
            "aria-label": `${T("custom.delete")}: ${customName(m)}` }, T("custom.delete"))))))
    : h("p", { class: "muted" }, T("custom.empty"));

  return h("section", { "aria-labelledby": "custom-title" },
    h("div", { class: "section-head" },
      h("h2", { id: "custom-title" }, T("custom.title")),
      h("p", { class: "muted small" }, T("custom.sub"))),
    h("div", { class: "card" }, list, holder, h("div", { class: "actions" }, addBtn)));
}

function customForm(meal, close) {
  const v = meal || { name: "", name_fi: "", prep_minutes: 30, veg_servings: 1, deconstructable: false, tags: [], in_rotation: false };
  const opts = state.meal_options;
  const error = h("p", { class: "form-error", role: "alert" });
  const field = (id, label, control, hint) => h("div", { class: "field" },
    h("label", { for: id }, label), control, hint ? h("span", { class: "hint" }, hint) : null);
  const select = (key, values) => h("select", { id: `cm-${key}` },
    h("option", { value: "" }, T("custom.choose")),
    values.map((x) => h("option", { value: x, selected: x === v[key] }, T(`opt.${key}.${x}`))));

  const nameFi = h("input", { type: "text", id: "cm-name-fi", value: v.name_fi || "", maxlength: "80", autocomplete: "off" });
  // For a meal saved with only a Finnish name, `name` holds the same text; show it only in the Finnish box.
  const enValue = v.name && v.name !== v.name_fi ? v.name : "";
  const nameEn = h("input", { type: "text", id: "cm-name-en", value: enValue, maxlength: "80", autocomplete: "off", lang: "en" });
  const minutes = h("input", { type: "number", id: "cm-minutes", min: "1", max: "600", step: "5", value: String(v.prep_minutes) });
  const protein = select("protein", opts.proteins);
  const carb = select("carb", opts.carbs);
  const format = select("format", opts.formats);
  const flavor = select("flavor", opts.flavors);
  const veg = h("select", { id: "cm-veg" }, [0, 1, 2, 3, 4, 5].map((n) =>
    h("option", { value: String(n), selected: n === v.veg_servings }, String(n))));
  const decon = h("input", { type: "checkbox", checked: !!v.deconstructable });
  const inRotation = h("input", { type: "checkbox", checked: !!v.in_rotation });
  const tags = new Set(v.tags || []);
  const tagChips = opts.tags.map((tag) => h("label", { class: "chip" },
    h("input", { type: "checkbox", value: tag, checked: tags.has(tag), dataset: { tag: "1" } }),
    h("span", {}, T(`tag.${tag}`))));

  const form = h("form", { class: "custom-form", novalidate: true, "aria-labelledby": "cm-title" },
    h("h3", { id: "cm-title" }, T(meal ? "custom.edit_title" : "custom.new_title")),
    h("div", { class: "form-grid" },
      field("cm-name-fi", T("custom.name_fi"), nameFi),
      field("cm-name-en", T("custom.name_en"), nameEn)),
    h("p", { class: "hint mb" }, T("custom.names_hint")),
    h("div", { class: "form-grid" },
      field("cm-minutes", T("custom.minutes"), minutes),
      field("cm-veg", T("custom.veg"), veg),
      field("cm-protein", T("custom.protein"), protein),
      field("cm-carb", T("custom.carb"), carb),
      field("cm-format", T("custom.format"), format),
      field("cm-flavor", T("custom.flavor"), flavor)),
    h("fieldset", { class: "field" }, h("legend", {}, T("custom.tags")), h("div", { class: "chips" }, tagChips)),
    h("label", { class: "check" }, decon, T("custom.decon")),
    h("label", { class: "check" }, inRotation, T("custom.in_rotation")),
    h("p", { class: "hint mb" }, T("custom.in_rotation.hint")),
    error,
    h("div", { class: "actions" },
      h("button", { type: "submit", class: "btn primary" }, T("custom.save")),
      h("button", { type: "button", class: "btn", onclick: close }, T("custom.cancel"))));

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    error.textContent = "";
    const body = {
      id: meal ? meal.id : undefined,
      lang,
      in_rotation: inRotation.checked,
      meal: {
        name: nameEn.value.trim(),
        name_fi: nameFi.value.trim(),
        prep_minutes: Number(minutes.value),
        veg_servings: Number(veg.value),
        protein: protein.value, carb: carb.value, format: format.value, flavor: flavor.value,
        deconstructable: decon.checked,
        tags: [...form.querySelectorAll("[data-tag]:checked")].map((i) => i.value),
      },
    };
    if (!body.meal.name && !body.meal.name_fi) { error.textContent = T("err.custom_name"); nameFi.focus(); return; }
    const mins = body.meal.prep_minutes;
    if (!Number.isInteger(mins) || mins < 1 || mins > 600) { error.textContent = T("err.custom_minutes"); minutes.focus(); return; }
    if (![protein, carb, format, flavor].every((s) => s.value)) { error.textContent = T("err.custom_choose"); return; }
    const btn = form.querySelector("button[type=submit]");
    btn.disabled = true;
    try {
      const res = await api("/api/custom-meal", body);
      await refresh({ keepDraft: true });
      toast(T("custom.saved", { name: res.name }));
    } catch (err) {
      error.textContent = err.message;
      btn.disabled = false;
    }
  });
  return form;
}

// ---------- boot ----------

document.addEventListener("DOMContentLoaded", () => {
  applyStaticText();
  for (const btn of document.querySelectorAll(".tab")) {
    btn.addEventListener("click", () => showTab(btn.dataset.tab));
  }
  for (const btn of document.querySelectorAll(".lang-btn")) {
    btn.addEventListener("click", () => setLang(btn.dataset.lang).catch((err) => toast(err.message, true)));
  }
  refresh().catch((err) => {
    const el = document.getElementById("loading");
    el.textContent = T("load.failed", { msg: err.message });
    el.className = "form-error";
  });
});
