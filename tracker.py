import json
import os
from datetime import date, datetime, timedelta

DATA_FILE = "macro_data.json"

def get_float_input(prompt):
    while True:
        try:
            value = input(prompt)
            if not value:
                return 0.0
            return float(value)
        except ValueError:
            print("Please enter a valid number (decimals are allowed).")

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            if "targets" not in data:
                data["targets"] = {"calories": 2000.0, "protein": 180.0, "carbs": 200.0, "fat": 50.0}
            return data
    return {
        "targets": {"calories": 2000.0, "protein": 180.0, "carbs": 200.0, "fat": 50.0},
        "custom_foods": {},  
        "daily_logs": {}     
    }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def get_today_string():
    return str(date.today())

def get_current_time():
    return datetime.now().strftime("%I:%M %p")

def initialize_today(data, today_str):
    if today_str not in data["daily_logs"]:
        data["daily_logs"][today_str] = {
            "totals": {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0},
            "entries": []
        }

def get_meal_type():
    print("\nSelect Meal Type:")
    print("[1] Breakfast")
    print("[2] Lunch")
    print("[3] Dinner")
    print("[4] Snack")
    choice = input("Choice (1-4): ").strip()
    mapping = {"1": "Breakfast", "2": "Lunch", "3": "Dinner", "4": "Snack"}
    return mapping.get(choice, "Snack")

def add_entry_to_log(data, today_str, meal, name, amount_str, cal, pro, carb, fat):
    entry = {
        "time": get_current_time(),
        "meal": meal,
        "name": name,
        "amount": amount_str,
        "calories": cal,
        "protein": pro,
        "carbs": carb,
        "fat": fat
    }
    data["daily_logs"][today_str]["entries"].append(entry)
    data["daily_logs"][today_str]["totals"]["calories"] += cal
    data["daily_logs"][today_str]["totals"]["protein"] += pro
    data["daily_logs"][today_str]["totals"]["carbs"] += carb
    data["daily_logs"][today_str]["totals"]["fat"] += fat

# ==========================================
# 1. LOGGING FUNCTIONS
# ==========================================

def quick_add(data):
    today_str = get_today_string()
    initialize_today(data, today_str)
    
    print("\n--- Quick Add Macros ---")
    meal = get_meal_type()
    cal = get_float_input("Calories (kcal): ")
    pro = get_float_input("Protein (g): ")
    carb = get_float_input("Carbs (g): ")
    fat = get_float_input("Fat (g): ")
    
    add_entry_to_log(data, today_str, meal, "Quick Add", "Custom", cal, pro, carb, fat)
    save_data(data)
    print("Successfully added to today's log!")

def log_custom_food(data):
    today_str = get_today_string()
    initialize_today(data, today_str)
    
    if not data["custom_foods"]:
        print("\nYour custom food library is empty.")
        return
        
    print("\n--- Custom Food Library ---")
    foods_list = list(data["custom_foods"].keys())
    for idx, food in enumerate(foods_list, 1):
        macros = data["custom_foods"][food]
        unit = macros.get("serving_unit", "serving")
        size = macros.get("serving_size", 1.0)
        print(f"{idx}. {food} ({macros['calories']} kcal per {size} {unit})")
        
    try:
        choice = int(input("\nSelect a food number to log: "))
        if 1 <= choice <= len(foods_list):
            selected_food = foods_list[choice - 1]
            macros = data["custom_foods"][selected_food]
            
            unit = macros.get("serving_unit", "serving")
            base_size = macros.get("serving_size", 1.0)
            
            amount_consumed = get_float_input(f"\nHow many {unit} did you have? (Base is {base_size}): ")
            meal = get_meal_type()
            
            multiplier = amount_consumed / base_size if base_size > 0 else 1
            final_cal = macros["calories"] * multiplier
            final_pro = macros["protein"] * multiplier
            final_carb = macros["carbs"] * multiplier
            final_fat = macros["fat"] * multiplier
            amount_str = f"{amount_consumed} {unit}"
            
            add_entry_to_log(data, today_str, meal, selected_food, amount_str, final_cal, final_pro, final_carb, final_fat)
            save_data(data)
            print(f"Logged {amount_str} of {selected_food} for {meal}!")
        else:
            print("Invalid selection.")
    except ValueError:
        print("Invalid input.")

# ==========================================
# 2. LIBRARY & RECIPE MANAGEMENT
# ==========================================

def save_custom_food(data):
    print("\n--- Save Custom Food ---")
    name = input("Food/Ingredient Name: ").strip().title()
    if not name: return
        
    serving_size = get_float_input("Base Serving Size (e.g., 100, 1): ")
    serving_unit = input("Serving Unit (e.g., g, oz, scoop): ").strip()
    
    print(f"\nEnter macros for {serving_size} {serving_unit} of {name}:")
    data["custom_foods"][name] = {
        "serving_size": serving_size,
        "serving_unit": serving_unit,
        "calories": get_float_input("Calories (kcal): "), 
        "protein": get_float_input("Protein (g): "), 
        "carbs": get_float_input("Carbs (g): "), 
        "fat": get_float_input("Fat (g): ")
    }
    save_data(data)
    print(f"Saved '{name}' to your library!")

def build_recipe(data):
    if not data["custom_foods"]:
        print("\nYou need saved foods in your library to build a recipe!")
        return
        
    print("\n--- Build a Recipe / Meal Template ---")
    recipe_name = input("Name this Meal (e.g., Chicken & Rice Bowl): ").strip().title()
    if not recipe_name: return

    total_cal = total_pro = total_carb = total_fat = 0.0
    foods_list = list(data["custom_foods"].keys())
    
    while True:
        print("\nAvailable Foods:")
        for idx, food in enumerate(foods_list, 1):
            print(f"{idx}. {food}")
            
        choice = input("\nSelect food number to add to recipe (or press Enter to finish): ").strip()
        if not choice: break
        
        try:
            choice_idx = int(choice)
            if 1 <= choice_idx <= len(foods_list):
                selected = foods_list[choice_idx - 1]
                macros = data["custom_foods"][selected]
                unit = macros.get("serving_unit", "serving")
                base_size = macros.get("serving_size", 1.0)
                
                amount = get_float_input(f"How many {unit} of {selected}? (Base: {base_size}): ")
                mult = amount / base_size if base_size > 0 else 1
                
                total_cal += macros["calories"] * mult
                total_pro += macros["protein"] * mult
                total_carb += macros["carbs"] * mult
                total_fat += macros["fat"] * mult
                print(f"Added to recipe. Current Recipe Calories: {total_cal:.1f}")
            else:
                print("Invalid number.")
        except ValueError:
            print("Invalid input.")
            
    if total_cal > 0:
        data["custom_foods"][recipe_name] = {
            "serving_size": 1.0,
            "serving_unit": "meal",
            "calories": total_cal, "protein": total_pro, "carbs": total_carb, "fat": total_fat
        }
        save_data(data)
        print(f"\nRecipe '{recipe_name}' saved! (Cal: {total_cal:.1f}, Pro: {total_pro:.1f}g)")

def edit_custom_library(data):
    if not data["custom_foods"]:
        print("\nLibrary is empty.")
        return
        
    print("\n--- Edit Custom Food Library ---")
    foods_list = list(data["custom_foods"].keys())
    for idx, food in enumerate(foods_list, 1):
        print(f"{idx}. {food}")
        
    try:
        choice = int(input("\nSelect a food to edit/delete: "))
        if 1 <= choice <= len(foods_list):
            selected = foods_list[choice - 1]
            print(f"\nEditing: {selected}")
            print("[1] Edit Macros/Servings")
            print("[2] Delete Item")
            action = input("Choice: ").strip()
            
            if action == "2":
                del data["custom_foods"][selected]
                save_data(data)
                print(f"Deleted '{selected}'.")
            elif action == "1":
                print("Press Enter to keep current values.")
                old = data["custom_foods"][selected]
                
                s_size = input(f"Serving Size ({old.get('serving_size', 1.0)}): ")
                s_unit = input(f"Serving Unit ({old.get('serving_unit', 'serving')}): ")
                cal = input(f"Calories ({old['calories']}): ")
                pro = input(f"Protein ({old['protein']}): ")
                carb = input(f"Carbs ({old['carbs']}): ")
                fat = input(f"Fat ({old['fat']}): ")
                
                if s_size: data["custom_foods"][selected]["serving_size"] = float(s_size)
                if s_unit: data["custom_foods"][selected]["serving_unit"] = s_unit
                if cal: data["custom_foods"][selected]["calories"] = float(cal)
                if pro: data["custom_foods"][selected]["protein"] = float(pro)
                if carb: data["custom_foods"][selected]["carbs"] = float(carb)
                if fat: data["custom_foods"][selected]["fat"] = float(fat)
                
                save_data(data)
                print("Food updated successfully!")
    except ValueError:
        print("Invalid input.")

# ==========================================
# 3. LOG MANAGEMENT (EDIT/DELETE)
# ==========================================

def manage_todays_log(data):
    today_str = get_today_string()
    initialize_today(data, today_str)
    entries = data["daily_logs"][today_str]["entries"]
    
    if not entries:
        print("\nNo entries logged today.")
        return
        
    print("\n--- Manage Today's Log ---")
    for idx, e in enumerate(entries, 1):
        print(f"{idx}. [{e['time']}] {e['meal']}: {e['name']} ({e['amount']}) -> {e['calories']:.1f} kcal")
        
    try:
        choice = int(input("\nSelect an entry number to modify: "))
        if 1 <= choice <= len(entries):
            entry_idx = choice - 1
            entry = entries[entry_idx]
            
            print(f"\nSelected: {entry['name']} ({entry['amount']})")
            print("[1] Delete Entry completely")
            print("[2] Edit Amount Consumed")
            action = input("Choice: ").strip()
            
            if action == "1" or action == "2":
                # Remove old macros from daily total
                data["daily_logs"][today_str]["totals"]["calories"] -= entry["calories"]
                data["daily_logs"][today_str]["totals"]["protein"] -= entry["protein"]
                data["daily_logs"][today_str]["totals"]["carbs"] -= entry["carbs"]
                data["daily_logs"][today_str]["totals"]["fat"] -= entry["fat"]
                
                if action == "1":
                    entries.pop(entry_idx)
                    print("Entry deleted and daily totals updated.")
                    
                elif action == "2":
                    if entry["name"] in data["custom_foods"]:
                        # Recalculate based on custom food library
                        macros = data["custom_foods"][entry["name"]]
                        unit = macros.get("serving_unit", "serving")
                        base_size = macros.get("serving_size", 1.0)
                        
                        new_amt = get_float_input(f"New amount consumed ({unit})? Base is {base_size}: ")
                        mult = new_amt / base_size if base_size > 0 else 1
                        
                        entry["amount"] = f"{new_amt} {unit}"
                        entry["calories"] = macros["calories"] * mult
                        entry["protein"] = macros["protein"] * mult
                        entry["carbs"] = macros["carbs"] * mult
                        entry["fat"] = macros["fat"] * mult
                    else:
                        # Manual edit for Quick Adds
                        print("\nThis was a Quick Add. Enter new manual macros:")
                        entry["calories"] = get_float_input("Calories (kcal): ")
                        entry["protein"] = get_float_input("Protein (g): ")
                        entry["carbs"] = get_float_input("Carbs (g): ")
                        entry["fat"] = get_float_input("Fat (g): ")
                        entry["amount"] = "Custom Edit"
                    
                    # Add new macros back to daily total
                    data["daily_logs"][today_str]["totals"]["calories"] += entry["calories"]
                    data["daily_logs"][today_str]["totals"]["protein"] += entry["protein"]
                    data["daily_logs"][today_str]["totals"]["carbs"] += entry["carbs"]
                    data["daily_logs"][today_str]["totals"]["fat"] += entry["fat"]
                    print("Entry updated successfully!")
                    
                save_data(data)
        else:
            print("Invalid selection.")
    except ValueError:
        print("Invalid input.")

# ==========================================
# 4. DASHBOARDS & TARGETS
# ==========================================

def draw_progress_bar(current, target, length=20):
    if target == 0: return ""
    percent = min(current / target, 1.0)
    filled = int(length * percent)
    bar = '█' * filled + '░' * (length - filled)
    return f"[{bar}] {percent*100:.0f}%"

def view_dashboard(data):
    today_str = get_today_string()
    initialize_today(data, today_str)
    totals = data["daily_logs"][today_str]["totals"]
    targets = data["targets"]
    
    print(f"\n==============================================")
    print(f"  TODAY'S DASHBOARD: {today_str}")
    print(f"==============================================")
    
    print(f" Calories : {totals['calories']:>6.1f} / {targets['calories']:<5.1f}  {draw_progress_bar(totals['calories'], targets['calories'])}")
    print(f" Protein  : {totals['protein']:>6.1f} / {targets['protein']:<5.1f}  {draw_progress_bar(totals['protein'], targets['protein'])}")
    print(f" Carbs    : {totals['carbs']:>6.1f} / {targets['carbs']:<5.1f}")
    print(f" Fat      : {totals['fat']:>6.1f} / {targets['fat']:<5.1f}")
    print(f"==============================================")

def set_targets(data):
    print("\n--- Edit Daily Targets ---")
    cal = input(f"Calories ({data['targets']['calories']}): ")
    pro = input(f"Protein ({data['targets']['protein']}): ")
    carb = input(f"Carbs ({data['targets']['carbs']}): ")
    fat = input(f"Fat ({data['targets']['fat']}): ")
    
    if cal: data["targets"]["calories"] = float(cal)
    if pro: data["targets"]["protein"] = float(pro)
    if carb: data["targets"]["carbs"] = float(carb)
    if fat: data["targets"]["fat"] = float(fat)
    save_data(data)

def view_history(data):
    print("\n==============================================")
    print("  7-DAY HISTORY & AVERAGES")
    print("==============================================")
    
    if not data["daily_logs"]:
        print("No logs found.")
        return
        
    dates = sorted(data["daily_logs"].keys(), reverse=True)[:7] # Get last 7 days
    
    avg_cal = avg_pro = 0
    valid_days = 0
    
    for d in dates:
        t = data["daily_logs"][d]["totals"]
        if t["calories"] > 0: # Only average days with actual logs
            avg_cal += t["calories"]
            avg_pro += t["protein"]
            valid_days += 1
            
        print(f" [{d}] Cal: {t['calories']:>5.0f} | Pro: {t['protein']:>4.0f}g")
        
    if valid_days > 0:
        print("-" * 46)
        print(f" 7-Day Avg:  Cal: {avg_cal/valid_days:>5.0f} | Pro: {avg_pro/valid_days:>4.0f}g")
    
    input("\nPress Enter to return...")

# ==========================================
# MAIN LOOP
# ==========================================

def main():
    data = load_data()
    
    while True:
        view_dashboard(data)
        
        print("\n--- LOGGING ---")
        print("[1] Quick Add Macros")
        print("[2] Log a Custom Food/Meal")
        print("[3] Edit/Delete Today's Logged Entries")
        
        print("\n--- LIBRARY ---")
        print("[4] Save a New Custom Food")
        print("[5] Build a Recipe/Meal Template")
        print("[6] Edit/Delete Custom Food Library")
        
        print("\n--- PROGRESS ---")
        print("[7] View 7-Day History & Averages")
        print("[8] Edit Daily Targets")
        print("[9] Exit")
        
        choice = input("\nChoose an option: ").strip()
        
        if choice == "1": quick_add(data)
        elif choice == "2": log_custom_food(data)
        elif choice == "3": manage_todays_log(data)
        elif choice == "4": save_custom_food(data)
        elif choice == "5": build_recipe(data)
        elif choice == "6": edit_custom_library(data)
        elif choice == "7": view_history(data)
        elif choice == "8": set_targets(data)
        elif choice == "9": 
            print("Goodbye!")
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()