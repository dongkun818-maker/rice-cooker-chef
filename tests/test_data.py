"""Tests that check the real recipe data for mistakes and safety gaps."""

import matcher

INGREDIENTS = matcher.load_ingredients()
RECIPES = matcher.load_recipes()
ALLERGENS = {"milk", "egg", "fish", "shellfish", "wheat", "soy", "peanut"}


def test_there_are_at_least_15_recipes_with_unique_ids():
    recipe_ids = [recipe["id"] for recipe in RECIPES]
    assert len(recipe_ids) >= 15
    assert len(recipe_ids) == len(set(recipe_ids))


def test_every_recipe_is_complete():
    for recipe in RECIPES:
        assert recipe["name"] and recipe["summary"], recipe["id"]
        assert recipe["minutes"] > 0 and recipe["servings"] > 0, recipe["id"]
        assert len(recipe["steps"]) >= 3, recipe["id"]
        assert recipe["done_when"], recipe["id"]
        assert len(recipe["safety"]) >= 1, recipe["id"]


def test_every_recipe_uses_known_ingredients_and_needs_at_least_one():
    for recipe in RECIPES:
        for item in recipe["ingredients"]:
            assert item["id"] in INGREDIENTS, (recipe["id"], item["id"])
            assert item["amount"], (recipe["id"], item["id"])
        required = [item for item in recipe["ingredients"] if not item.get("optional", False)]
        assert len(required) >= 1, recipe["id"]


def test_every_ingredient_is_used_and_has_valid_details():
    used_ids = {item["id"] for recipe in RECIPES for item in recipe["ingredients"]}
    assert used_ids == set(INGREDIENTS)
    for ingredient in INGREDIENTS.values():
        assert isinstance(ingredient["price_cents"], int) and ingredient["price_cents"] > 0
        assert set(ingredient["allergens"]) <= ALLERGENS


def test_no_ingredient_name_points_to_two_ingredients():
    owner_of_name = {}
    for ingredient_id, ingredient in INGREDIENTS.items():
        for name in [ingredient["name"]] + ingredient["aliases"]:
            simple_name = matcher.simplify_word(name)
            assert owner_of_name.get(simple_name, ingredient_id) == ingredient_id, name
            owner_of_name[simple_name] = ingredient_id


def test_steps_only_use_a_rice_cooker():
    forbidden_tools = ["oven", "stove", "microwave", "frying pan", "skillet", "kettle", "blender"]
    for recipe in RECIPES:
        for step in recipe["steps"]:
            for tool in forbidden_tools:
                assert tool not in step.lower(), (recipe["id"], tool)


def test_egg_recipes_say_to_cook_the_egg_until_firm():
    for recipe in RECIPES:
        if "eggs" in [item["id"] for item in recipe["ingredients"]]:
            assert "firm" in recipe["done_when"], recipe["id"]


def test_milk_recipes_warn_about_boiling_over():
    for recipe in RECIPES:
        if "milk" in [item["id"] for item in recipe["ingredients"]]:
            assert any("boils over" in tip for tip in recipe["safety"]), recipe["id"]


def test_some_recipes_work_without_a_fridge():
    no_fridge_recipes = [recipe for recipe in RECIPES if not matcher.needs_fridge(recipe, INGREDIENTS)]
    assert len(no_fridge_recipes) >= 5


def test_every_ingredient_name_and_alias_can_be_typed():
    for ingredient_id, ingredient in INGREDIENTS.items():
        for name in [ingredient["name"]] + ingredient["aliases"]:
            found, unknown = matcher.read_typed_ingredients(name, INGREDIENTS)
            assert found == {ingredient_id}, name
            assert unknown == [], name


def test_general_words_get_a_suggestion():
    for word, ingredient_id in matcher.GENERAL_WORDS.items():
        found, unknown = matcher.read_typed_ingredients(word, INGREDIENTS)
        assert found == set(), word
        assert unknown[0]["suggestion"] == INGREDIENTS[ingredient_id]["name"], word


def test_chicken_does_not_suggest_chickpeas():
    _, unknown = matcher.read_typed_ingredients("chicken", INGREDIENTS)
    assert unknown[0]["suggestion"] is None
