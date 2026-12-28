"""The web part of Rice Cooker Chef.

Each function below answers one page address (a "route"). The functions read
the user's form, ask matcher.py for an answer, and fill in an HTML template.
"""

import math

from flask import Flask, abort, render_template, request

import matcher

DEFAULT_BUDGET = "5"
MAX_BUDGET_DOLLARS = 1000
MAX_TYPED_LENGTH = 500

app = Flask(__name__)

INGREDIENTS = matcher.load_ingredients()
RECIPES = matcher.load_recipes()


@app.template_filter("dollars")
def format_dollars(cents):
    """Turn 250 into "$2.50"."""
    return f"${cents / 100:.2f}"


def group_ingredients_by_category():
    categories = {}
    for ingredient in INGREDIENTS.values():
        categories.setdefault(ingredient["category"], []).append(ingredient)
    return categories


def list_allergens():
    allergens = set()
    for ingredient in INGREDIENTS.values():
        allergens.update(ingredient["allergens"])
    return sorted(allergens)


def read_budget(budget_text):
    """Return (budget in cents, error message). One of the two is always None."""
    try:
        dollars = float(budget_text.strip().removeprefix("$"))
    except ValueError:
        return None, "Enter your budget as a number, such as 5 or 7.50."

    # float() also accepts "nan" and "inf", which are not real budgets.
    if not math.isfinite(dollars):
        return None, "Enter your budget as a number, such as 5 or 7.50."
    if dollars < 0:
        return None, "Your budget cannot be below 0. Enter 0 to use only what you have."
    if dollars > MAX_BUDGET_DOLLARS:
        return None, f"Enter a budget of {MAX_BUDGET_DOLLARS} dollars or less."
    return round(dollars * 100), None


def read_form():
    """Collect everything the user entered into one dictionary."""
    typed_text = request.args.get("typed", "")[:MAX_TYPED_LENGTH]
    checked_ids = {item for item in request.args.getlist("have") if item in INGREDIENTS}
    typed_ids, unknown_words = matcher.read_typed_ingredients(typed_text, INGREDIENTS)
    return {
        "typed_text": typed_text,
        "checked_ids": checked_ids,
        "owned_ids": checked_ids | typed_ids,
        "unknown_words": unknown_words,
        "budget_text": request.args.get("budget", DEFAULT_BUDGET),
        "vegetarian": request.args.get("vegetarian") == "yes",
        "no_fridge": request.args.get("no_fridge") == "yes",
        "avoid": [name for name in request.args.getlist("avoid") if name in list_allergens()],
    }


def show_form(form, error=None):
    return render_template(
        "index.html",
        form=form,
        error=error,
        categories=group_ingredients_by_category(),
        allergens=list_allergens(),
        recipe_count=len(RECIPES),
    )


@app.route("/")
def home():
    return show_form(read_form())


@app.route("/results")
def results():
    form = read_form()
    budget_cents, error = read_budget(form["budget_text"])
    if error is not None:
        return show_form(form, error), 400

    groups = matcher.find_recipes(
        RECIPES,
        INGREDIENTS,
        form["owned_ids"],
        budget_cents,
        vegetarian_only=form["vegetarian"],
        no_fridge=form["no_fridge"],
        avoid_allergens=form["avoid"],
    )
    owned_names = sorted(INGREDIENTS[item]["name"] for item in form["owned_ids"])
    return render_template(
        "results.html",
        form=form,
        groups=groups,
        budget_cents=budget_cents,
        owned_names=owned_names,
        query=request.query_string.decode(),
    )


@app.route("/recipe/<recipe_id>")
def recipe_page(recipe_id):
    for recipe in RECIPES:
        if recipe["id"] == recipe_id:
            return render_template(
                "recipe.html",
                recipe=recipe,
                ingredients=INGREDIENTS,
                owned_ids=read_form()["owned_ids"],
                allergens=sorted(matcher.get_allergens(recipe, INGREDIENTS)),
                vegetarian=matcher.is_vegetarian(recipe, INGREDIENTS),
                fridge=matcher.needs_fridge(recipe, INGREDIENTS),
                query=request.query_string.decode(),
            )
    abort(404)


@app.route("/safety")
def safety():
    return render_template("safety.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run()
