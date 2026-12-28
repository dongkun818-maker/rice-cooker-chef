"""Tests that open the real pages, the way a browser would."""

import pytest

import app as web_app


@pytest.fixture
def client():
    return web_app.app.test_client()


def test_home_page_shows_the_form(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "What do you have?" in response.text
    assert "White rice" in response.text


def test_results_show_ready_and_affordable_recipes(client):
    response = client.get("/results?have=oats&have=banana&have=peanut_butter&budget=1")
    assert response.status_code == 200
    assert "Cook now" in response.text
    assert "Peanut Butter Banana Oatmeal" in response.text
    # The apple oatmeal needs an apple and cinnamon ($2.30), so $1 is not enough.
    assert "You are $1.30 short." in response.text


def test_typed_ingredients_work_together_with_ticked_ones(client):
    response = client.get("/results?have=oats&typed=Bananas,+PB&budget=0")
    assert "Cook now" in response.text


def test_unknown_ingredient_is_reported(client):
    response = client.get("/results?typed=dragonfruit&budget=5")
    assert "dragonfruit" in response.text
    assert "None of our recipes use it yet." in response.text


@pytest.mark.parametrize("bad_budget", ["", "abc", "-1", "nan", "inf", "1001"])
def test_bad_budget_shows_an_error_and_keeps_the_answers(client, bad_budget):
    response = client.get(f"/results?have=rice&typed=tuna&budget={bad_budget}")
    assert response.status_code == 400
    assert 'role="alert"' in response.text
    assert 'value="rice" checked' in response.text
    assert 'value="tuna"' in response.text


@pytest.mark.parametrize("text, cents", [("5", 500), ("$7.50", 750), (" 0 ", 0), ("0.29", 29)])
def test_good_budgets_become_cents(text, cents):
    assert web_app.read_budget(text) == (cents, None)


def test_impossible_filters_explain_what_to_do(client):
    every_allergen = "&".join(f"avoid={name}" for name in web_app.list_allergens())
    response = client.get(f"/results?budget=0&vegetarian=yes&no_fridge=yes&{every_allergen}")
    assert response.status_code == 200
    assert "Nothing fits your budget yet." in response.text


def test_fake_ingredient_ids_are_ignored(client):
    response = client.get("/results?have=not_real&avoid=not_real&budget=5")
    assert response.status_code == 200
    assert "nothing yet" in response.text


def test_user_text_cannot_inject_html(client):
    response = client.get("/results?typed=<script>alert(1)</script>&budget=5")
    assert "<script>" not in response.text


def test_every_recipe_page_opens(client):
    for recipe in web_app.RECIPES:
        response = client.get(f"/recipe/{recipe['id']}")
        assert response.status_code == 200
        assert "It is done when:" in response.text


def test_recipe_page_remembers_what_you_have(client):
    response = client.get("/recipe/tuna-corn-rice?have=rice&budget=5")
    assert "You have it" in response.text
    assert "/results?have=rice&amp;budget=5" in response.text


def test_safety_page_opens(client):
    assert client.get("/safety").status_code == 200


def test_unknown_pages_return_404(client):
    assert client.get("/recipe/not-a-recipe").status_code == 404
    assert client.get("/nothing-here").status_code == 404


# ---------- Bugs found by testing like a picky user ----------

@pytest.mark.parametrize("odd_budget", ["1e2", "1_0", "5,50", "¥5", "五", "9" * 400])
def test_odd_budgets_are_rejected(odd_budget):
    budget_cents, error = web_app.read_budget(odd_budget)
    assert budget_cents is None
    assert error is not None


def test_budget_error_moves_the_user_to_the_budget_box(client):
    assert "autofocus" in client.get("/results?budget=-5").text
    assert "autofocus" not in client.get("/").text


def test_chinese_ingredient_asks_for_english(client):
    response = client.get("/results", query_string={"typed": "米饭", "budget": "5"})
    assert "Please type ingredients in English" in response.text
    assert "None of our recipes use it yet." not in response.text


def test_very_long_word_is_shortened_and_can_wrap(client):
    response = client.get("/results", query_string={"typed": "x" * 500, "budget": "5"})
    message = response.text.split('<div class="notice">')[1].split("</div>")[0]
    assert "x" * 41 not in message
    assert "overflow-wrap: anywhere" in client.get("/static/style.css").text


def test_no_fridge_user_is_told_to_skip_cold_optional_food(client):
    page = client.get("/recipe/one-pot-tomato-pasta?no_fridge=yes&budget=5").text
    assert "Skip this, it needs a fridge" in page
    assert "Keep cold" not in page


def test_shared_recipe_link_goes_back_to_the_home_page(client):
    page = client.get("/recipe/egg-congee").text
    assert "Find more recipes" in page
    assert "All my recipes" not in page
