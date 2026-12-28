# Rice Cooker Chef

Enter the food you have and the money you can spend. Get recipes you can make with only an electric rice cooker.

- **Event:** Cosmo Hacks 2026, theme "Tech for Student or Community Life"
- **Division:** College+
- **Team:** solo entry by Dongkun Liu

## Problem

Many students live in a room with no kitchen. Most recipe sites assume a stove, an oven and a full fridge, so students have to work out for themselves what one small appliance can cook, and what they can afford.

## Solution

Rice Cooker Chef starts from what a student really has:

- **Ingredients:** tap them or type them. Typing understands plurals and common names, such as "ramen" for instant noodles, and suggests a fix for typos.
- **Budget:** the app adds up the price of the required ingredients you are missing. It shows what you can cook now, what fits your budget, and what costs a little more.
- **No fridge:** one tap hides every recipe that needs cold storage.
- **Diet:** show vegetarian recipes only, or hide recipes that contain a listed allergen.
- **Safety:** each recipe says how to tell when the food is done. No recipe uses raw meat, poultry or fish.

There are 20 recipes, and 10 of them need no fridge.

## Tools

- Python and [Flask](https://flask.palletsprojects.com/) for the web app
- HTML and CSS for the pages, with no JavaScript
- JSON files for the recipes and prices
- [pytest](https://pytest.org/) for the tests

The app uses no API, account, database or paid service. Once installed, it runs offline.

## How to run

You need Python 3.10 or newer. Put the project in a folder with a short path, such as `C:\projects\rice-cooker-chef`, because Windows can fail to install packages in very long paths.

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

macOS or Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Then open <http://127.0.0.1:5000>.

To run the tests on Windows (use `.venv/bin/python` on macOS or Linux):

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## How it works

1. `app.py` reads the form and checks the budget.
2. `matcher.py` turns typed words into known ingredients, applies the filters and compares each recipe with what the user has.
3. Recipes are sorted into three groups. Recipes that need the fewest purchases come first in the budget group.
4. The files in `templates/` display the result.

The matching uses plain rules, not AI, so the same answers always give the same recipes.

## How AI was used

This project was built with a lot of help from Claude Code, an AI coding assistant by Anthropic.

- **I picked** the idea.
- **Claude Code wrote** the first version of the code, page design, recipes, price estimates, tests, this README and the demo script. It also ran the tests and checked the pages in a browser.
- **The demo video** was recorded and edited automatically by Claude Code. Its voiceover is an AI-generated voice (Kokoro, a free open-source text-to-speech model, voice "am_michael") reading the demo script. It is not a recording of me.
- **The app itself uses no AI** when it runs.

## Limits

- The recipes were written with AI and have not all been cooked in a real rice cooker. Times and water amounts may need adjusting for your model.
- Prices are rough US estimates, not live store prices. The budget covers a whole pack of each missing ingredient and applies to one recipe at a time.
- Allergen information is general. Always read the label on your own food.
- The app has not been tested with users yet.

## Credits

Food safety guidance: [FoodSafety.gov safe temperatures](https://www.foodsafety.gov/food-safety-charts/safe-minimum-internal-temperatures), [USDA leftovers](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/leftovers-and-food-safety) and [Health Canada on beans](https://www.canada.ca/en/health-canada/services/food-nutrition/food-safety/chemical-contaminants/natural-toxins/lectins-legumes.html).

All work was done during the Cosmo Hacks 2026 build period. No earlier project was reused.
