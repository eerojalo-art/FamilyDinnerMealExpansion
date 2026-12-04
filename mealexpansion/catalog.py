"""Built-in meal catalog: common "rut" staples plus bridge meals that chain from them.

International meals are offered everywhere. Country packs (currently Finland) add traditional
family meals and healthier variants of them when the household's `country` matches.

Allergen tags are approximate and recipe-dependent; always check actual ingredients.
"""

from __future__ import annotations

from typing import Iterable

from .models import Household, Meal

_INTERNATIONAL: list[tuple] = [
    # id, English name, Finnish name, protein, carb, veg, minutes, format, flavor, deconstructable, tags
    # --- typical rut staples ---
    ("spaghetti-bolognese", "Spaghetti bolognese", "Spagetti bolognese",
     "red_meat", "refined", 1, 30, "pasta", "tomato", False, ("gluten",)),
    ("mac-and-cheese", "Mac and cheese", "Juustomakaroni",
     "dairy", "refined", 0, 20, "pasta", "cheesy", False, ("gluten", "dairy")),
    ("chicken-nuggets-fries", "Chicken nuggets and fries", "Kananugetit ja ranskalaiset",
     "poultry", "refined", 0, 25, "finger_food", "crispy", False, ("gluten",)),
    ("cheese-pizza", "Cheese pizza", "Juustopizza",
     "dairy", "refined", 0, 25, "pizza", "cheesy", False, ("gluten", "dairy")),
    ("beef-tacos", "Beef tacos", "Jauhelihatacot",
     "red_meat", "refined", 1, 20, "tacos", "tex_mex", True, ("dairy",)),
    ("hamburgers", "Hamburgers", "Hampurilaiset",
     "red_meat", "refined", 0, 25, "sandwich", "grilled", False, ("gluten",)),
    ("grilled-cheese-tomato-soup", "Grilled cheese and tomato soup", "Lämpimät juustoleivät ja tomaattikeitto",
     "dairy", "refined", 1, 15, "sandwich", "cheesy", False, ("gluten", "dairy")),
    ("chicken-fried-rice", "Chicken fried rice", "Paistettu riisi kanalla",
     "poultry", "refined", 1, 25, "bowl", "soy_ginger", False, ("soy", "egg")),
    # --- bridge meals ---
    ("lentil-bolognese", "Lentil bolognese on whole-wheat spaghetti", "Linssibolognese täysjyväspagetilla",
     "legumes", "whole_grain", 2, 35, "pasta", "tomato", False, ("gluten",)),
    ("turkey-meatballs-ww-spaghetti", "Turkey meatballs with whole-wheat spaghetti", "Kalkkunalihapullat ja täysjyväspagetti",
     "poultry", "whole_grain", 1, 35, "pasta", "tomato", False, ("gluten", "egg")),
    ("pasta-e-fagioli", "Pasta e fagioli (pasta and bean soup)", "Pasta e fagioli (pasta-papukeitto)",
     "legumes", "refined", 2, 30, "soup", "tomato", False, ("gluten",)),
    ("broccoli-mac-and-cheese", "Whole-wheat broccoli mac and cheese", "Täysjyväjuustomakaroni parsakaalilla",
     "dairy", "whole_grain", 1, 25, "pasta", "cheesy", False, ("gluten", "dairy")),
    ("fish-sticks-sweet-potato", "Baked fish sticks with sweet potato wedges", "Uunikalapuikot ja bataattilohkot",
     "fish", "starchy_veg", 1, 30, "finger_food", "crispy", True, ("fish", "gluten")),
    ("crispy-tofu-nuggets", "Crispy baked tofu nuggets with carrot sticks", "Rapeat tofunugetit ja porkkanatikut",
     "tofu", "refined", 1, 30, "finger_food", "crispy", True, ("soy", "gluten")),
    ("sheet-pan-chicken-sweet-potato", "Sheet-pan chicken, sweet potato and green beans", "Pellillinen kanaa, bataattia ja vihreitä papuja",
     "poultry", "starchy_veg", 2, 40, "sheet_pan", "herby", True, ()),
    ("whole-wheat-veggie-pizza", "Make-your-own whole-wheat veggie pizza", "Itse täytettävä täysjyväkasvispizza",
     "dairy", "whole_grain", 1, 30, "pizza", "cheesy", True, ("gluten", "dairy")),
    ("black-bean-quesadillas", "Black bean and cheese quesadillas", "Mustapapu-juustoquesadillat",
     "legumes", "whole_grain", 1, 20, "tacos", "tex_mex", True, ("gluten", "dairy")),
    ("fish-tacos", "Mild fish tacos", "Miedot kalatacot",
     "fish", "refined", 1, 25, "tacos", "tex_mex", True, ("fish",)),
    ("turkey-black-bean-tacos", "Turkey and black bean tacos", "Kalkkuna-mustapaputacot",
     "poultry", "whole_grain", 1, 25, "tacos", "tex_mex", True, ()),
    ("burrito-bowls", "Build-your-own bean burrito bowls", "Kokoa itse -papuburritokulhot",
     "legumes", "whole_grain", 2, 30, "bowl", "tex_mex", True, ("dairy",)),
    ("veggie-egg-fried-rice", "Veggie egg fried rice with brown rice", "Paistettu täysjyväriisi kasviksilla ja kananmunalla",
     "eggs", "whole_grain", 2, 25, "bowl", "soy_ginger", False, ("soy", "egg")),
    ("teriyaki-salmon-bowls", "Teriyaki salmon rice bowls", "Teriyakilohi-riisikulhot",
     "fish", "whole_grain", 2, 30, "bowl", "soy_ginger", True, ("fish", "soy")),
    ("peanut-noodles-tofu", "Peanut noodles with tofu and veggies", "Maapähkinänuudelit tofulla ja kasviksilla",
     "tofu", "whole_grain", 2, 25, "bowl", "soy_ginger", False, ("peanut", "soy", "gluten")),
    ("mild-chickpea-curry", "Mild coconut chickpea curry with brown rice", "Mieto kookos-kikhernecurry ja täysjyväriisi",
     "legumes", "whole_grain", 2, 30, "bowl", "mild_curry", False, ()),
    ("lentil-sloppy-joes", "Lentil sloppy joes on whole-wheat buns", "Linssi-sloppy joet täysjyväsämpylöissä",
     "legumes", "whole_grain", 1, 25, "sandwich", "tomato", False, ("gluten",)),
    ("salmon-burgers", "Salmon burgers on whole-wheat buns", "Lohiburgerit täysjyväsämpylöissä",
     "fish", "whole_grain", 1, 25, "sandwich", "grilled", False, ("fish", "gluten", "egg")),
    ("turkey-veggie-burgers", "Turkey and zucchini burgers", "Kalkkuna-kesäkurpitsaburgerit",
     "poultry", "whole_grain", 1, 25, "sandwich", "grilled", False, ("gluten",)),
    ("minestrone", "Minestrone with beans", "Papuminestrone",
     "legumes", "whole_grain", 3, 40, "soup", "tomato", False, ("gluten",)),
    ("breakfast-for-dinner", "Breakfast for dinner: spinach eggs and whole-grain pancakes", "Aamiaista päivälliseksi: pinaattimunakokkeli ja täysjyvälettuset",
     "eggs", "whole_grain", 1, 20, "breakfast", "sweet", True, ("gluten", "egg", "dairy")),
    ("tuna-pasta-ww", "Tuna and tomato pasta with whole-wheat pasta", "Tonnikala-tomaattipasta täysjyväpastasta",
     "fish", "whole_grain", 1, 20, "pasta", "tomato", False, ("fish", "gluten")),
]

_FINLAND: list[tuple] = [
    # --- everyday Finnish family staples ---
    ("makaronilaatikko", "Macaroni and minced meat casserole", "Makaronilaatikko",
     "red_meat", "refined", 0, 55, "casserole", "homestyle", False, ("gluten", "egg", "dairy")),
    ("jauhelihakastike-perunat", "Minced meat sauce with boiled potatoes", "Jauhelihakastike ja perunat",
     "red_meat", "starchy_veg", 0, 30, "plate", "homestyle", False, ("gluten", "dairy")),
    ("lihapullat-muusi", "Meatballs with mashed potatoes and lingonberry", "Lihapullat, perunamuusi ja puolukka",
     "red_meat", "starchy_veg", 0, 40, "plate", "homestyle", False, ("gluten", "egg", "dairy")),
    ("kalapuikot-muusi", "Fish fingers with mashed potatoes", "Kalapuikot ja perunamuusi",
     "fish", "starchy_veg", 0, 25, "finger_food", "crispy", False, ("fish", "gluten", "dairy")),
    ("nakkikastike-perunat", "Sausage sauce with potatoes", "Nakkikastike ja perunat",
     "red_meat", "starchy_veg", 0, 30, "plate", "homestyle", False, ("gluten", "dairy")),
    ("makkarakeitto", "Sausage and vegetable soup", "Makkarakeitto",
     "red_meat", "starchy_veg", 1, 35, "soup", "homestyle", False, ()),
    ("broilerikastike-riisi", "Mild chicken curry sauce with rice", "Broilerikastike ja riisi",
     "poultry", "refined", 1, 30, "bowl", "mild_curry", False, ("dairy",)),
    # --- traditional and healthier Finnish bridge meals ---
    ("lohikeitto", "Creamy salmon soup", "Lohikeitto",
     "fish", "starchy_veg", 1, 35, "soup", "creamy", False, ("fish", "dairy")),
    ("hernekeitto-pannari", "Pea soup with oven pancake", "Hernekeitto ja pannukakku",
     "legumes", "refined", 1, 25, "soup", "homestyle", False, ("gluten", "egg", "dairy")),
    ("punainen-linssikeitto", "Red lentil soup", "Punainen linssikeitto",
     "legumes", "none", 2, 30, "soup", "creamy", False, ()),
    ("harkis-makaronilaatikko", "Fava bean macaroni casserole with whole-grain macaroni", "Härkis-makaronilaatikko täysjyvämakaronista",
     "legumes", "whole_grain", 1, 55, "casserole", "homestyle", False, ("gluten", "egg", "dairy")),
    ("lohilaatikko", "Salmon and potato bake", "Lohilaatikko",
     "fish", "starchy_veg", 1, 60, "casserole", "creamy", False, ("fish", "egg", "dairy")),
    ("kaalilaatikko", "Cabbage and minced meat casserole", "Kaalilaatikko",
     "red_meat", "refined", 2, 75, "casserole", "homestyle", False, ()),
    ("uunilohi-perunat", "Oven-baked salmon with dill potatoes", "Uunilohi ja tilliperunat",
     "fish", "starchy_veg", 1, 35, "plate", "herby", False, ("fish",)),
    ("kasvispyorykat-muusi", "Veggie balls with mashed potatoes and lingonberry", "Kasvispyörykät, perunamuusi ja puolukka",
     "legumes", "starchy_veg", 1, 40, "plate", "homestyle", False, ("gluten", "egg", "dairy")),
    ("broilerijauheliha-kastike", "Chicken mince sauce with potatoes and grated carrot", "Broilerijauhelihakastike, perunat ja porkkanaraaste",
     "poultry", "starchy_veg", 1, 30, "plate", "homestyle", False, ("gluten", "dairy")),
    ("nyhtokaura-tacot", "Pulled oat tacos", "Nyhtökauratacot",
     "legumes", "whole_grain", 1, 25, "tacos", "tex_mex", True, ("gluten",)),
    ("pinaattiletut", "Spinach pancakes with lingonberry jam", "Pinaattiletut ja puolukkahillo",
     "eggs", "refined", 1, 25, "breakfast", "sweet", True, ("gluten", "egg", "dairy")),
    ("broileri-kasvisvuoka", "Oven chicken and root vegetable bake", "Uunibroileri ja juuresvuoka",
     "poultry", "starchy_veg", 2, 50, "sheet_pan", "herby", True, ()),
]


def _build(rows: list[tuple], countries: tuple[str, ...] = ()) -> list[Meal]:
    return [
        Meal(id=r[0], name=r[1], name_fi=r[2], protein=r[3], carb=r[4], veg_servings=r[5],
             prep_minutes=r[6], format=r[7], flavor=r[8], deconstructable=r[9], tags=r[10],
             countries=countries)
        for r in rows
    ]


BUILTIN_MEALS: tuple[Meal, ...] = tuple(_build(_INTERNATIONAL) + _build(_FINLAND, ("FI",)))


def available_in(meal: Meal, country: str) -> bool:
    return not meal.countries or country in meal.countries


def build_catalog(extra: Iterable[Meal] = (), country: str | None = None) -> dict[str, Meal]:
    """Return id -> Meal for built-ins plus extras. Extras override built-ins with the same id.

    With `country=None` every meal is included; otherwise only meals available in that country.
    """
    catalog = {m.id: m for m in BUILTIN_MEALS}
    for meal in extra:
        catalog[meal.id] = meal
    if country is None:
        return catalog
    return {k: m for k, m in catalog.items() if available_in(m, country)}


def household_catalog(household: Household) -> dict[str, Meal]:
    return build_catalog(household.custom_meals, country=household.country)


def is_avoided(meal: Meal, avoid: Iterable[str]) -> bool:
    avoid_set = set(avoid)
    return meal.protein in avoid_set or any(tag in avoid_set for tag in meal.tags)


def resolve(ids: Iterable[str], catalog: dict[str, Meal]) -> list[Meal]:
    meals = []
    for meal_id in ids:
        if meal_id not in catalog:
            raise ValueError(f"unknown meal id {meal_id!r} for this country; add it under "
                             f"custom_meals or run `catalog` to list ids")
        meals.append(catalog[meal_id])
    return meals
