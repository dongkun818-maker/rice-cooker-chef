# Demo video script

Target length: about 2 minutes. The video must be between 2 and 3 minutes, and your division must come first.

## Before you record

1. Start the app and open <http://127.0.0.1:5000>.
2. Make the browser window narrow, so it looks like a phone.
3. Close other tabs and turn off notifications.
4. Open `matcher.py` in an editor and scroll to `check_recipe`.

## Script

### 0:00 to 0:10, home page

> I am competing in the College+ division. Hi, I'm Dongkun Liu, a first-year college student, and this is Rice Cooker Chef.

### 0:10 to 0:31, home page

> Many students live in a room with no kitchen. Most recipe sites expect a stove, an oven and a full fridge. But a rice cooker is small and cheap, and it can cook much more than rice. My app answers one question: what can I make right now, with the food and money I have?

### 0:31 to 1:05, use the app

**Do:** type `tuna, corn` in the box at the top. Tap White rice and Soy sauce. Set the budget to `3`. Tap "I have no fridge". Tap the red "Find recipes" button, which stays at the bottom of a narrow window.

> I can type what I have, like tuna and corn, or just tap it. I also have rice and soy sauce. I have three dollars to spend, and no fridge.

**Do:** point at "Cook now" and its dark card, then scroll to "Within your budget".

> The red light means I can cook this now: Tuna Corn Rice. The amber light shows recipes that fit my budget. Each card is a small shopping list, with what to buy and about how much it costs. These prices are estimates, not live store prices.

### 1:05 to 1:22, open Tuna Corn Rice

**Do:** scroll slowly through the ingredients, steps and safety box. Tap the number of one step, so it turns into a check mark.

> Every recipe uses only a rice cooker. I can check off the steps, and it tells me how to know when the food is done. For safety, no recipe uses raw meat, and every recipe has safety tips.

### 1:22 to 1:49, show `check_recipe` in the editor

> I built it with Python and Flask. The recipes are in a JSON file. This function finds the missing ingredients, adds up their prices, and compares the total with the budget. It needs no paid API. I used Claude Code, an AI assistant, to write most of the code, the recipes and the tests. I picked the idea.

### 1:49 to 2:02, back to the home page

> Next, I want to test it with students and add local prices. Rice Cooker Chef: no kitchen, no problem. Thank you for watching.

## After you record

- Check that the length is between 2:00 and 3:00.
- Check that the first sentence names your division.
- Watch it once with sound on a phone.
