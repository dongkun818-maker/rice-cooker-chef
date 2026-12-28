# 项目讲解(给自己看)

比赛允许用 AI,但要求你**看懂自己的项目,并能说明 AI 是怎么用的**。请对着代码读完这份文件。

## 一句话介绍

用户输入手上的食材和预算,程序告诉他只用一个电饭煲能做什么菜。

## 点击 "Find recipes" 之后发生了什么

1. 浏览器把表单内容放在网址里,发给 `/results`。例如 `/results?have=rice&budget=3`。
2. `app.py` 的 `read_form()` 读出食材和筛选条件,`read_budget()` 检查预算是不是合理的数字。
3. `matcher.py` 的 `find_recipes()` 逐个检查 20 道菜。
4. 每道菜先过筛选(素食、没有冰箱、过敏原),再由 `check_recipe()` 算出缺什么、要花多少钱。
5. 结果分成三组:现在就能做、预算内、超预算。
6. `templates/results.html` 把结果显示成网页。

## 每个文件是做什么的

| 文件 | 作用 |
|---|---|
| `app.py` | 网站部分。每个 `@app.route` 对应一个网址 |
| `matcher.py` | 核心逻辑。认食材、算钱、筛选、排序,和网页无关 |
| `data/recipes.json` | 20 道菜:食材、步骤、怎样算熟、安全提示 |
| `data/ingredients.json` | 34 种食材:估计价格、是否要冷藏、是否素食、过敏原、别名 |
| `templates/base.html` | 所有页面共用的外框(顶部和底部) |
| `templates/index.html` | 首页表单 |
| `templates/results.html` | 结果页 |
| `templates/recipe.html` | 单道菜的页面 |
| `templates/safety.html` | 烹饪安全规则 |
| `templates/404.html` | 网址不存在时显示的页面 |
| `static/style.css` | 颜色、字体和手机排版 |
| `static/cooker.svg` | 电饭煲图标 |
| `tests/test_matcher.py` | 用一份很小的假菜单测试核心逻辑 |
| `tests/test_data.py` | 检查真实菜谱有没有漏写内容或安全提示 |
| `tests/test_app.py` | 模拟浏览器打开每个页面 |
| `requirements.txt` | 需要安装的 Python 包 |
| `.gitignore` | 告诉 Git 哪些文件不用保存 |
| `README.md` | 给评委看的项目说明 |
| `DEMO_SCRIPT.md` | 演示视频的台词 |

## 需要看懂的几个概念

- **Flask**:一个 Python 工具,让函数可以返回网页。
- **路由(route)**:网址和函数的对应关系。访问 `/safety` 就会运行 `safety()`。
- **模板(template)**:带空位的 HTML。`{{ recipe.name }}` 会被换成真正的菜名。
- **JSON**:存数据的文本格式,很像 Python 的列表和字典。
- **集合(set)**:不会重复的一组东西。用 `in` 判断有没有某种食材很方便。
- **用"分"算钱**:小数在电脑里会有误差,所以 2.50 美元存成整数 250。

## 评委可能会问的问题

回答时用简单的英语就好,不用背。

**1. Why did you choose this problem?**
很多学生住在没有厨房的宿舍,而普通菜谱都默认你有炉子。请换成你自己的真实经历,不要编。
> Many students have no kitchen, but most recipes need a stove. A rice cooker is small and cheap.

**2. How does the matching work?**
对每道菜,找出缺少的必需食材,把价格加起来,再和预算比较。
> For each recipe, I find the missing required ingredients, add their prices, and compare the total with the budget.

**3. Why not use an AI API to create recipes?**
AI 现场生成的菜谱可能不安全,而且要花钱、要联网。固定的菜谱可以提前检查。
> Fixed recipes can be checked for safety. They are also free, fast and work offline.

**4. How did you use AI?**
如实回答:大部分代码、菜谱、测试和文档的初稿是 Claude Code 写的。题目、功能和要求是你定的。再说一件你自己做过的事。
> Claude Code wrote most of the first version. I chose the problem and the features, and I can explain how the code works.

**5. Are the prices real?**
不是实时价格,是美国超市的大概估计,也是 AI 写的。可以在 `ingredients.json` 里改。
> They are rough estimates, not live prices. I can edit them in one JSON file.

**6. Are the recipes safe? Did you test them?**
菜谱不用生肉、生鱼,鸡蛋要煮到全熟,安全规则参考了美国和加拿大政府网站。你做过哪几道就说哪几道,没做过就直说。
> No recipe uses raw meat or fish, and the safety rules follow government guidance. I have cooked [number] of them myself.

**7. What happens if the user makes a typo?**
程序会提示 "Did you mean ...?",但不会自己替用户改,因为猜错食材可能有过敏风险。
> The app suggests the closest name, but the user decides.

**8. Why does the allergen filter check optional ingredients too?**
这样更安全:就算花生酱是可选的,花生过敏的人也不会看到这道菜。没有冰箱的筛选则不看可选食材,因为跳过就行。
> It is the safer choice for people with allergies.

**9. What do your tests check?**
检查预算刚好够和差一分钱的情况、筛选、错误输入、每个页面能否打开,还有每道鸡蛋菜谱是否写明要煮熟。
> They check budget limits, filters, bad input, every page, and safety text in the recipes.

**10. What was the hardest part?**
这个要说你自己的真实感受。例如弄懂 `app.py` 和 `matcher.py` 怎么配合。

**11. What would you do next?**
找同学试用、加入本地价格、把更多菜谱真的做一遍。
> I want to test it with students, add local prices and cook more of the recipes.

## 练习:自己动手改一改

改过之后你会更懂代码,回答评委也更有底气。

1. 在 `ingredients.json` 里把一种食材的价格改成你附近超市的价格。
2. 在 `app.py` 里把 `DEFAULT_BUDGET` 从 `"5"` 改成别的数字。
3. 在 `recipes.json` 里照着现有格式加一道你会做的菜。

每次改完都运行一次测试:

```powershell
.\.venv\Scripts\python.exe -m pytest
```
