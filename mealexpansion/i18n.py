"""Translations for text generated on the server (tips and upgrade suggestions).

UI labels live in web/app.js; meal names live on each Meal (`name`, `name_fi`).
"""

from __future__ import annotations

LANGUAGES = ("en", "fi")

TEXT: dict[str, dict[str, str]] = {
    "en": {
        "trait.format": "format",
        "trait.flavor": "flavor",
        "trait.carb": "base",
        "trait.protein": "protein",
        "trait.deconstructable": "build-your-own style",
        "note.retry": "Try #{n}. Tastes often take several tries to grow on kids.",
        "note.close_to": "Close to {anchor} (same {traits}).",
        "note.serve_side": "Serve with {side}.",
        "note.serve_default": "Serve with a side everyone already eats.",
        "note.deconstruct": "Put components out separately so everyone builds their own plate.",
        "note.taste": "Ask for one no-pressure taste; a familiar fallback is fine.",
        "upgrade.veg": ("Put one familiar vegetable on the table (carrot sticks, cucumber, peas). "
                        "No pressure to eat it; just keep offering."),
        "upgrade.whole_grain": ("Mix half whole-grain into the usual pasta/rice/bread. A 50/50 blend is "
                                "rarely noticed, and you can shift the ratio over time."),
        "upgrade.legume_swap": ("Swap about a third of the ground meat for cooked lentils or finely chopped "
                                "mushrooms. Same texture, more fibre."),
        "err.custom_name": "Give the meal a name (up to 80 characters).",
        "err.custom_minutes": "Cooking time must be 1–600 minutes.",
        "err.custom_veg": "Vegetable servings must be 0–5.",
        "err.custom_unknown": "That meal isn't one of your own meals.",
        "err.custom_in_use": ("{name} is already in saved plans or your progress history, so it can't be "
                              "deleted. You can untick it from your regular meals instead."),
        "err.rotation_empty": "Keep at least one regular meal.",
    },
    "fi": {
        "trait.format": "ruokatyyppi",
        "trait.flavor": "maku",
        "trait.carb": "lisuke",
        "trait.protein": "proteiini",
        "trait.deconstructable": "kokoa itse -tyyli",
        "note.retry": "{n}. maistelukerta. Lapset tottuvat uusiin makuihin usein vasta useamman maistamisen jälkeen.",
        "note.close_to": "Muistuttaa tuttua ruokaa {anchor}: sama {traits}.",
        "note.serve_side": "Tarjoa rinnalla tuttu lisuke: {side}.",
        "note.serve_default": "Tarjoa rinnalla tuttu lisuke, joka maistuu kaikille.",
        "note.deconstruct": "Laita ainekset pöytään erikseen, niin jokainen kokoaa oman annoksensa.",
        "note.taste": "Pyydä maistamaan yksi pala ilman painostusta. Tuttu varavaihtoehto on ihan ok.",
        "upgrade.veg": ("Laita pöytään yksi tuttu kasvis (porkkanatikkuja, kurkkua, herneitä). "
                        "Syömään ei tarvitse painostaa, kunhan sitä tarjotaan aina uudelleen."),
        "upgrade.whole_grain": ("Sekoita tavalliseen pastaan, riisiin tai leipään puolet täysjyvää. "
                                "Puolet ja puolet -sekoitusta tuskin huomaa, ja osuutta voi kasvattaa vähitellen."),
        "upgrade.legume_swap": ("Korvaa noin kolmasosa jauhelihasta keitetyillä linsseillä tai hienonnetuilla "
                                "sienillä. Rakenne pysyy samana, ja kuitua tulee enemmän."),
        "err.custom_name": "Anna ruoalle nimi (enintään 80 merkkiä).",
        "err.custom_minutes": "Valmistusajan on oltava 1–600 minuuttia.",
        "err.custom_veg": "Kasvisannoksia voi olla 0–5.",
        "err.custom_unknown": "Tämä ruoka ei ole omien ruokienne listalla.",
        "err.custom_in_use": ("{name} on jo tallennetuissa suunnitelmissa tai edistymishistoriassa, joten sitä "
                              "ei voi poistaa. Voit sen sijaan poistaa ruksin vakioruokien listalta."),
        "err.rotation_empty": "Vakioruokia on oltava vähintään yksi.",
    },
}


def check_lang(lang: str | None) -> str:
    if lang in (None, ""):
        return "en"
    if lang not in LANGUAGES:
        raise ValueError(f"unknown language {lang!r}; use one of {list(LANGUAGES)}")
    return lang


def t(lang: str, key: str, **kwargs: object) -> str:
    return TEXT[check_lang(lang)][key].format(**kwargs)
