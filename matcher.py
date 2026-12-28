"""The "brain" of Rice Cooker Chef.

This file knows nothing about web pages. It loads the recipe data,
understands what the user typed, and decides which recipes to show.
All money is stored in cents (whole numbers) to avoid rounding errors.
"""

import difflib
import json
import re
import unicodedata
from pathlib import Path

DATA_FOLDER = Path(__file__).parent / "data"

READY = "ready"
AFFORDABLE = "affordable"
OVER_BUDGET = "over_budget"

# Foods can be separated by any of these signs, or by the word "and".
SEPARATORS = r"[,;/&+\n\t\u3001]|\band\b"

# Words that are too general to accept, but where we know a good suggestion.
GENERAL_WORDS = {
    "bean": "canned_black_beans",
    "sausage": "cooked_sausage",
    "spaghetti": "pasta",
    "tomato": "canned_tomatoes",
    "vegetable": "frozen_vegetables",
    "veggie": "frozen_vegetables",
}


# ---------- Loading data ----------

def load_ingredients():
    """Return a dictionary: ingredient id -> ingredient details."""
    text = (DATA_FOLDER / "ingredients.json").read_text(encoding="utf-8")
    ingredients_by_id = {}
    for ingredient in json.loads(text):
        ingredients_by_id[ingredient["id"]] = ingredient
    return ingredients_by_id


def load_recipes():
    """Return the list of recipes."""
    text = (DATA_FOLDER / "recipes.json").read_text(encoding="utf-8")
    return json.loads(text)


# ---------- Understanding typed ingredients ----------

def simplify_word(text):
    """Make "  Tomatoes " and "tomato" look the same, so they can match."""
    # Replace punctuation and numbers with spaces: "2 eggs!" becomes "eggs".
    text = re.sub(r"[\W\d_]+", " ", text.lower()).strip()
    if text.endswith("oes"):
        return text[:-2]
    if text.endswith("s") and not text.endswith("ss"):
        return text[:-1]
    return text


def build_name_lookup(ingredients_by_id):
    """Return a dictionary: every simplified name or alias -> ingredient id."""
    name_lookup = {}
    for ingredient_id, ingredient in ingredients_by_id.items():
        all_names = [ingredient["name"], ingredient_id.replace("_", " ")]
        all_names = all_names + ingredient["aliases"]
        for name in all_names:
            name_lookup[simplify_word(name)] = ingredient_id
    return name_lookup


def suggest_ingredient(simple_word, name_lookup):
    """Return the id of a likely ingredient, or None if nothing is close."""
    if simple_word in GENERAL_WORDS:
        return GENERAL_WORDS[simple_word]
    # 0.82 accepts "potatto" for "potato" but rejects "chicken" for "chickpea".
    close_names = difflib.get_close_matches(simple_word, list(name_lookup), n=1, cutoff=0.82)
    if len(close_names) > 0:
        return name_lookup[close_names[0]]
    return None


def read_typed_ingredients(typed_text, ingredients_by_id):
    """Split text such as "eggs, tuna" into known ids and unknown words.

    Each unknown word comes with a suggestion, or None if nothing is close.
    We never swap in the suggestion ourselves: the user decides.
    """
    name_lookup = build_name_lookup(ingredients_by_id)
    found_ids = set()
    unknown_words = []
    words_seen = set()

    # NFKC turns full-width signs from Chinese keyboards into normal ones.
    typed_text = unicodedata.normalize("NFKC", typed_text)

    for typed_word in re.split(SEPARATORS, typed_text, flags=re.IGNORECASE):
        typed_word = typed_word.strip()
        simple_word = simplify_word(typed_word)
        if typed_word == "" or simple_word in words_seen:
            continue
        words_seen.add(simple_word)

        if simple_word in name_lookup:
            found_ids.add(name_lookup[simple_word])
            continue

        suggested_id = suggest_ingredient(simple_word, name_lookup)
        suggestion = None
        if suggested_id in ingredients_by_id:
            suggestion = ingredients_by_id[suggested_id]["name"]
        unknown_words.append({
            "word": typed_word,
            "suggestion": suggestion,
            "is_english": typed_word.isascii(),
        })

    return found_ids, unknown_words


# ---------- Facts about one recipe ----------

def get_allergens(recipe, ingredients_by_id):
    """Collect allergens from every ingredient, including optional ones."""
    allergens = set()
    for item in recipe["ingredients"]:
        allergens.update(ingredients_by_id[item["id"]]["allergens"])
    return allergens


def is_vegetarian(recipe, ingredients_by_id):
    for item in recipe["ingredients"]:
        if not ingredients_by_id[item["id"]]["vegetarian"]:
            return False
    return True


def needs_fridge(recipe, ingredients_by_id):
    """Optional ingredients do not count, because the user can skip them."""
    for item in recipe["ingredients"]:
        is_required = not item.get("optional", False)
        if is_required and ingredients_by_id[item["id"]]["needs_fridge"]:
            return True
    return False


# ---------- Choosing recipes ----------

def recipe_passes_filters(recipe, ingredients_by_id, vegetarian_only, no_fridge, avoid_allergens):
    if vegetarian_only and not is_vegetarian(recipe, ingredients_by_id):
        return False
    if no_fridge and needs_fridge(recipe, ingredients_by_id):
        return False
    if get_allergens(recipe, ingredients_by_id) & set(avoid_allergens):
        return False
    return True


def check_recipe(recipe, owned_ids, budget_cents, ingredients_by_id):
    """Work out what is missing, what it costs, and which group it belongs to."""
    owned_count = 0
    missing = []
    for item in recipe["ingredients"]:
        if item["id"] in owned_ids:
            if not item.get("optional", False):
                owned_count += 1
        elif not item.get("optional", False):
            missing.append(ingredients_by_id[item["id"]])

    cost_cents = sum(ingredient["price_cents"] for ingredient in missing)

    if len(missing) == 0:
        status = READY
    elif cost_cents <= budget_cents:
        status = AFFORDABLE
    else:
        status = OVER_BUDGET

    return {
        "recipe": recipe,
        "status": status,
        "missing": missing,
        "cost_cents": cost_cents,
        "owned_count": owned_count,
        "short_by_cents": max(0, cost_cents - budget_cents),
    }


def find_recipes(recipes, ingredients_by_id, owned_ids, budget_cents,
                 vegetarian_only=False, no_fridge=False, avoid_allergens=()):
    """Return three lists of results: ready, affordable and over budget."""
    groups = {READY: [], AFFORDABLE: [], OVER_BUDGET: []}

    for recipe in recipes:
        if recipe_passes_filters(recipe, ingredients_by_id, vegetarian_only, no_fridge, avoid_allergens):
            result = check_recipe(recipe, owned_ids, budget_cents, ingredients_by_id)
            groups[result["status"]].append(result)

    # Fastest first when nothing needs buying.
    groups[READY].sort(key=lambda result: result["recipe"]["minutes"])
    # Fewest things to buy first. Ties: uses more of the user's food, then cheaper.
    groups[AFFORDABLE].sort(
        key=lambda result: (len(result["missing"]), -result["owned_count"], result["cost_cents"])
    )
    # Closest to the budget first.
    groups[OVER_BUDGET].sort(key=lambda result: result["short_by_cents"])
    return groups
