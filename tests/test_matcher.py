"""Tests for the matching rules. They use a tiny fake menu, so the expected
answers are easy to check by hand."""

import pytest

import matcher


def make_ingredient(name, price_cents, needs_fridge=False, vegetarian=True, allergens=(), aliases=()):
    return {
        "name": name,
        "price_cents": price_cents,
        "needs_fridge": needs_fridge,
        "vegetarian": vegetarian,
        "allergens": list(allergens),
        "aliases": list(aliases),
    }


INGREDIENTS = {
    "rice": make_ingredient("White rice", 200),
    "eggs": make_ingredient("Eggs", 400, needs_fridge=True, allergens=["egg"]),
    "tuna": make_ingredient("Canned tuna", 100, vegetarian=False, allergens=["fish"], aliases=["tuna"]),
    "cheese": make_ingredient("Cheese", 300, needs_fridge=True, allergens=["milk"]),
    "potato": make_ingredient("Potatoes", 100),
}

EGG_RICE = {"id": "egg-rice", "minutes": 40, "ingredients": [{"id": "rice"}, {"id": "eggs"}]}
TUNA_RICE = {
    "id": "tuna-rice",
    "minutes": 30,
    "ingredients": [{"id": "rice"}, {"id": "tuna"}, {"id": "cheese", "optional": True}],
}
RECIPES = [EGG_RICE, TUNA_RICE]


def ids_in(group):
    return [result["recipe"]["id"] for result in group]


def find(owned_ids, budget_cents, **filters):
    return matcher.find_recipes(RECIPES, INGREDIENTS, owned_ids, budget_cents, **filters)


# ---------- Typed ingredients ----------

def test_typed_text_ignores_case_spaces_and_plurals():
    found, unknown = matcher.read_typed_ingredients("  EGG , potato,\nwhite  rice", INGREDIENTS)
    assert found == {"eggs", "potato", "rice"}
    assert unknown == []


def test_typed_alias_is_understood():
    found, _ = matcher.read_typed_ingredients("tuna", INGREDIENTS)
    assert found == {"tuna"}


def test_typo_gets_a_suggestion_but_is_not_added():
    found, unknown = matcher.read_typed_ingredients("potatto", INGREDIENTS)
    assert found == set()
    assert unknown == [{"word": "potatto", "suggestion": "Potatoes", "is_english": True}]


def test_unknown_food_has_no_suggestion():
    _, unknown = matcher.read_typed_ingredients("dragonfruit", INGREDIENTS)
    assert unknown == [{"word": "dragonfruit", "suggestion": None, "is_english": True}]


def test_empty_text_finds_nothing():
    assert matcher.read_typed_ingredients(" , ,\n", INGREDIENTS) == (set(), [])


# ---------- Budget ----------

def test_recipe_is_ready_when_only_optional_items_are_missing():
    groups = find({"rice", "tuna"}, 0)
    assert ids_in(groups["ready"]) == ["tuna-rice"]
    assert groups["ready"][0]["cost_cents"] == 0


def test_cost_counts_only_missing_required_items():
    groups = find({"rice"}, 1000)
    costs = {result["recipe"]["id"]: result["cost_cents"] for result in groups["affordable"]}
    assert costs == {"egg-rice": 400, "tuna-rice": 100}


def test_budget_equal_to_cost_is_affordable():
    assert ids_in(find({"rice"}, 100)["affordable"]) == ["tuna-rice"]


def test_budget_one_cent_too_low_is_over_budget():
    groups = find({"rice"}, 99)
    assert groups["affordable"] == []
    assert groups["over_budget"][0]["recipe"]["id"] == "tuna-rice"
    assert groups["over_budget"][0]["short_by_cents"] == 1


# ---------- Order ----------

def test_ready_recipes_are_fastest_first():
    assert ids_in(find({"rice", "eggs", "tuna"}, 0)["ready"]) == ["tuna-rice", "egg-rice"]


def test_affordable_recipes_with_fewer_missing_items_come_first():
    # Egg rice needs 1 item ($2). Tuna rice needs 2 items ($3).
    assert ids_in(find({"eggs"}, 1000)["affordable"]) == ["egg-rice", "tuna-rice"]


# ---------- Filters ----------

def test_vegetarian_filter_hides_fish():
    assert ids_in(find(set(), 1000, vegetarian_only=True)["affordable"]) == ["egg-rice"]


def test_no_fridge_filter_ignores_optional_items():
    # Tuna rice stays, because the cheese that needs a fridge is optional.
    assert ids_in(find(set(), 1000, no_fridge=True)["affordable"]) == ["tuna-rice"]


def test_allergen_filter_also_checks_optional_items():
    # Safer choice: milk is hidden even though the cheese is optional.
    assert ids_in(find(set(), 1000, avoid_allergens=["milk"])["affordable"]) == ["egg-rice"]


# ---------- Bugs found by testing like a picky user ----------

@pytest.mark.parametrize("typed_text", [
    "eggs，tuna", "eggs、tuna", "eggs；tuna", "eggs; tuna", "eggs/tuna", "eggs\ttuna", "eggs and tuna", "Eggs AND tuna",
])
def test_many_separators_work(typed_text):
    found, unknown = matcher.read_typed_ingredients(typed_text, INGREDIENTS)
    assert found == {"eggs", "tuna"}
    assert unknown == []


@pytest.mark.parametrize("typed_text", ["egg.", "EGGS!!", "2 eggs", "(eggs)", "ｅｇｇｓ"])
def test_punctuation_and_numbers_are_ignored(typed_text):
    found, _ = matcher.read_typed_ingredients(typed_text, INGREDIENTS)
    assert found == {"eggs"}


def test_repeated_unknown_food_is_reported_once():
    _, unknown = matcher.read_typed_ingredients("kale, kale, Kale!", INGREDIENTS)
    assert [item["word"] for item in unknown] == ["kale"]


def test_text_without_letters_is_still_reported():
    _, unknown = matcher.read_typed_ingredients("🍚", INGREDIENTS)
    assert [item["word"] for item in unknown] == ["🍚"]


def test_chinese_text_is_marked_as_not_english():
    _, unknown = matcher.read_typed_ingredients("米饭", INGREDIENTS)
    assert unknown == [{"word": "米饭", "suggestion": None, "is_english": False}]
