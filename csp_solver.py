# csp_solver.py - ПОЛНАЯ ИСПРАВЛЕННАЯ ВЕРСИЯ

from recipes_organized import RECIPES

# ===== БАЗОВЫЕ ПРОДУКТЫ (ВСЕГДА ЕСТЬ ДОМА) =====
BASIC_INGREDIENTS = {
    "соль", "сахар", "перец", "чёрный перец", "специи", "лавровый лист",
    "масло", "растительное масло", "оливковое масло", "сливочное масло",
    "мука", "сода", "разрыхлитель", "дрожжи", "какао-порошок",
    "вода", "уксус", "лимонный сок",
    "чай", "кофе", "какао",
    "лук", "чеснок", "морковь", "картофель",
    "зелень", "укроп", "петрушка", "базилик",
    "хлеб", "сухари", "панировка",
    "рис", "гречка", "овсянка", "манка", "пшено", "перловка", "кукурузная крупа",
    "макароны", "спагетти", "лапша", "вермишель",
    "молоко", "кефир", "сметана", "сливки", "йогурт", "творог", "сыр",
    "яйца", "яичный белок", "яичный желток",
    "кефир", "ряженка", "простокваша"
}

# ===== КАРТА АЛЛЕРГИЙ =====
ALLERGY_MAP = {
    "лактоза": ["молоко", "кефир", "сметана", "сливки", "йогурт", "простокваша", "ряженка", "сыр", "творог", "сливочное масло"],
    "глютен": ["мука", "хлеб", "макароны", "спагетти", "лапша", "вермишель", "сухари", "панировка", "блины", "оладьи", "печенье", "кекс", "шарлотка"],
    "рыба": ["рыба", "тунец", "лосось", "скумбрия", "минтай", "треска", "сайра", "сельдь", "горбуша", "рыбный фарш"],
    "орехи": ["грецкие орехи", "фундук", "миндаль", "кешью", "арахис", "лесные орехи", "кокос"],
    "яйца": ["яйца", "яичный белок", "яичный желток"],
    "курица": ["курица", "куриный фарш", "куриная грудка", "куриные бёдра", "куриные крылья"],
    "говядина": ["говядина", "говяжий фарш"],
    "свинина": ["свинина", "свиной фарш"],
    "морепродукты": ["креветки", "кальмары", "мидии", "крабовые палочки", "осьминог"]
}


def can_cook(recipe, user_products, allergies):
    """Проверяет, можно ли приготовить блюдо"""
    if not recipe.get("ingredients"):
        return False
    
    # Расширяем продукты (мясо → фарш)
    expanded = list(user_products)
    meat_list = ["курица", "говядина", "свинина", "мясо", "индейка", "телятина", "баранина"]
    if any(p in user_products for p in meat_list):
        expanded.append("фарш")
        if "курица" in user_products:
            expanded.append("куриный фарш")
        if "говядина" in user_products:
            expanded.append("говяжий фарш")
    
    # Проверка аллергий
    for allergy in allergies:
        if allergy in ALLERGY_MAP:
            for forbidden in ALLERGY_MAP[allergy]:
                if forbidden in recipe["ingredients"]:
                    return False
    
    # Проверка ингредиентов: нужен ХОТЯ БЫ ОДИН совпадающий продукт
    for ing in recipe["ingredients"]:
        if ing in BASIC_INGREDIENTS:
            continue
        if ing in expanded:
            return True
    
    # Если в рецепте нет небазовых ингредиентов — тоже можно готовить
    non_basic = [ing for ing in recipe["ingredients"] if ing not in BASIC_INGREDIENTS]
    if not non_basic:
        return True
    
    return False


def find_recipes(meal_type, user_products, allergies, used_names, limit=2):
    """Находит лучшие рецепты по типу"""
    found = []
    
    # Приоритетные порядки для разных типов блюд
    if meal_type == "завтрак":
        priority = ["каша", "яйца", "омлет", "яичниц", "сырник", "бутерброд", "гренк", "тост", "творог"]
    elif meal_type == "суп":
        priority = ["куриный", "борщ", "щи", "рассольник", "солянка", "грибной", "рыбный", "картофельный"]
    elif meal_type == "салат":
        priority = ["огурц", "помидор", "свекл", "морков", "капуст", "греческий", "цезарь", "оливье"]
    elif meal_type == "напиток":
        priority = ["чай", "кофе", "вода", "кефир", "молоко", "сок", "компот", "морс"]
    elif meal_type == "закуска":
        priority = ["огурец", "помидор", "сыр", "бутерброд", "гренк", "яблоко", "банан"]
    else:
        priority = []
    
    # Сначала ищем по приоритету
    for p in priority:
        for name, data in RECIPES.items():
            if name in used_names or name in found:
                continue
            if data.get("meal_type") != meal_type:
                continue
            if p.lower() in name.lower() and can_cook(data, user_products, allergies):
                found.append(name)
                if len(found) >= limit:
                    return found
    
    # Если не нашли по приоритету — ищем все подходящие
    candidates = []
    for name, data in RECIPES.items():
        if name in used_names or name in found:
            continue
        if data.get("meal_type") != meal_type:
            continue
        if not can_cook(data, user_products, allergies):
            continue
        
        match_count = sum(1 for ing in data["ingredients"] if ing in user_products)
        candidates.append((name, match_count))
    
    candidates.sort(key=lambda x: x[1], reverse=True)
    for name, _ in candidates[:limit]:
        if name not in found:
            found.append(name)
    
    return found


def add_to_shopping_list(shopping_list, recipe_name, user_products, allergies):
    """Добавляет ингредиенты в список покупок"""
    if recipe_name not in RECIPES:
        return
    
    allergic = set()
    for allergy in allergies:
        if allergy in ALLERGY_MAP:
            allergic.update(ALLERGY_MAP[allergy])
    
    for ing in RECIPES[recipe_name]["ingredients"]:
        if ing in BASIC_INGREDIENTS:
            continue
        if ing in allergic:
            continue
        if ing not in user_products:
            shopping_list.add(ing)


def generate_full_menu(stock, max_time, diet, allergies, include_dessert=True):
    """Генерирует полное меню на день"""
    
    user_products = [p.strip().lower() for p in stock if p.strip()]
    allergies_list = [a.strip().lower() for a in allergies if a.strip() if a.strip()]
    
    print("\n" + "="*60)
    print("🍅 ПРОДУКТЫ ПОЛЬЗОВАТЕЛЯ:", user_products)
    print("⚠️ АЛЛЕРГИИ:", allergies_list if allergies_list else "нет")
    print("="*60)
    
    menu = {
        "breakfast": {"main": [], "drink": []},
        "snack_morning": {"main": []},
        "lunch": {"salad": [], "first": [], "second": [], "drink": [], "dessert": []},
        "snack_evening": {"main": []},
        "dinner": {"salad": [], "second": [], "drink": []}
    }
    
    shopping_list = set()
    used_recipes = []
    
    # ===== ЗАВТРАК =====
    menu["breakfast"]["main"] = find_recipes("завтрак", user_products, allergies_list, used_recipes, 2)
    for r in menu["breakfast"]["main"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["breakfast"]["drink"] = find_recipes("напиток", user_products, allergies_list, used_recipes, 2)
    for r in menu["breakfast"]["drink"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    # ===== ПЕРЕКУС (10:00) =====
    menu["snack_morning"]["main"] = find_recipes("закуска", user_products, allergies_list, used_recipes, 2)
    for r in menu["snack_morning"]["main"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    # ===== ОБЕД =====
    menu["lunch"]["salad"] = find_recipes("салат", user_products, allergies_list, used_recipes, 2)
    for r in menu["lunch"]["salad"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["lunch"]["first"] = find_recipes("суп", user_products, allergies_list, used_recipes, 2)
    for r in menu["lunch"]["first"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["lunch"]["second"] = find_recipes("горячее", user_products, allergies_list, used_recipes, 2)
    for r in menu["lunch"]["second"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["lunch"]["drink"] = find_recipes("напиток", user_products, allergies_list, used_recipes, 2)
    for r in menu["lunch"]["drink"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    if include_dessert:
        menu["lunch"]["dessert"] = find_recipes("десерт", user_products, allergies_list, used_recipes, 2)
        for r in menu["lunch"]["dessert"]:
            used_recipes.append(r)
            add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    # ===== ПОЛДНИК (16:00) =====
    menu["snack_evening"]["main"] = find_recipes("закуска", user_products, allergies_list, used_recipes, 2)
    for r in menu["snack_evening"]["main"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    # ===== УЖИН =====
    menu["dinner"]["salad"] = find_recipes("салат", user_products, allergies_list, used_recipes, 2)
    for r in menu["dinner"]["salad"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["dinner"]["second"] = find_recipes("горячее", user_products, allergies_list, used_recipes, 2)
    for r in menu["dinner"]["second"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    menu["dinner"]["drink"] = find_recipes("напиток", user_products, allergies_list, used_recipes, 2)
    for r in menu["dinner"]["drink"]:
        used_recipes.append(r)
        add_to_shopping_list(shopping_list, r, user_products, allergies_list)
    
    # ===== ПОДСЧЁТ КАЛОРИЙ (ДИАПАЗОН) =====
    def get_cal(r, half=False):
        if not r or r not in RECIPES:
            return 0
        cal = RECIPES[r].get("calories", 0)
        return cal // 2 if half else cal
    
    # Минимальная калорийность (первые варианты)
    cal_min = 0
    # Максимальная калорийность (вторые варианты, если есть)
    cal_max = 0
    
    # Завтрак
    if menu["breakfast"]["main"]:
        cal_min += get_cal(menu["breakfast"]["main"][0])
        cal_max += get_cal(menu["breakfast"]["main"][-1]) if len(menu["breakfast"]["main"]) > 1 else get_cal(menu["breakfast"]["main"][0])
    if menu["breakfast"]["drink"]:
        cal_min += get_cal(menu["breakfast"]["drink"][0])
        cal_max += get_cal(menu["breakfast"]["drink"][-1]) if len(menu["breakfast"]["drink"]) > 1 else get_cal(menu["breakfast"]["drink"][0])
    
    # Перекус
    if menu["snack_morning"]["main"]:
        cal_min += get_cal(menu["snack_morning"]["main"][0], True)
        cal_max += get_cal(menu["snack_morning"]["main"][-1], True) if len(menu["snack_morning"]["main"]) > 1 else get_cal(menu["snack_morning"]["main"][0], True)
    
    # Обед
    for cat in ["salad", "first", "second", "drink"]:
        if menu["lunch"][cat]:
            cal_min += get_cal(menu["lunch"][cat][0])
            cal_max += get_cal(menu["lunch"][cat][-1]) if len(menu["lunch"][cat]) > 1 else get_cal(menu["lunch"][cat][0])
    if menu["lunch"]["dessert"]:
        cal_min += get_cal(menu["lunch"]["dessert"][0], True)
        cal_max += get_cal(menu["lunch"]["dessert"][-1], True) if len(menu["lunch"]["dessert"]) > 1 else get_cal(menu["lunch"]["dessert"][0], True)
    
    # Полдник
    if menu["snack_evening"]["main"]:
        cal_min += get_cal(menu["snack_evening"]["main"][0], True)
        cal_max += get_cal(menu["snack_evening"]["main"][-1], True) if len(menu["snack_evening"]["main"]) > 1 else get_cal(menu["snack_evening"]["main"][0], True)
    
    # Ужин
    for cat in ["salad", "second", "drink"]:
        if menu["dinner"][cat]:
            cal_min += get_cal(menu["dinner"][cat][0])
            cal_max += get_cal(menu["dinner"][cat][-1]) if len(menu["dinner"][cat]) > 1 else get_cal(menu["dinner"][cat][0])
    
    # Меняем местами, если min > max
    if cal_min > cal_max:
        cal_min, cal_max = cal_max, cal_min
    
    if cal_min == cal_max:
        calories_str = f"{cal_min} ккал"
    else:
        calories_str = f"{cal_min} - {cal_max} ккал"
    
    return menu, sorted(list(shopping_list)), calories_str


def generate_multiple_menus(stock, max_time, diet, allergies, include_dessert=True, count=5):
    """Генерирует несколько вариантов меню"""
    menus = []
    shopping_lists = []
    calories_list = []
    for _ in range(count):
        menu, shopping, calories = generate_full_menu(stock, max_time, diet, allergies, include_dessert)
        menus.append(menu)
        shopping_lists.append(shopping)
        calories_list.append(calories)
    return menus, shopping_lists, calories_list