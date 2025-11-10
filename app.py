from flask import Flask, render_template, request, redirect, url_for
import json
import os

app = Flask(__name__)

DATA_FILE = "user_data.json"

# ----------------------------
# Helper: Load & Save Data
# ----------------------------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ----------------------------
# AI Diet Recommendation Logic
# ----------------------------
def ai_diet_recommendation(name, gender, age, height, weight, goal, activity, diet_type):
    # Step 1: BMR calculation
    if gender == "male":
        bmr = 88.36 + (13.4 * weight) + (4.8 * height) - (5.7 * age)
    else:
        bmr = 447.6 + (9.2 * weight) + (3.1 * height) - (4.3 * age)

    # Step 2: Adjust by activity
    activity_factor = {"low": 1.2, "moderate": 1.55, "high": 1.9}
    bmr *= activity_factor.get(activity, 1.2)

    # Step 3: Goal adjustment
    if goal == "weight_loss":
        calories = bmr - 400
    elif goal == "muscle_gain":
        calories = bmr + 400
    else:
        calories = bmr

    calories = int(calories)

    # Step 4: BMI
    bmi = round(weight / ((height / 100) ** 2), 1)
    if bmi < 18.5:
        bmi_status = "Underweight"
    elif 18.5 <= bmi < 25:
        bmi_status = "Normal weight"
    elif 25 <= bmi < 30:
        bmi_status = "Overweight"
    else:
        bmi_status = "Obese"

    # Step 5: Unique 7-day meal plan
    meal_options = {
        "vegetarian": [
            ["Oats with fruits", "Vegetable biryani with dal", "Paneer curry & roti"],
            ["Idli & chutney", "Rajma rice bowl", "Palak paneer with chapati"],
            ["Fruit smoothie", "Veg pulao with curd", "Mixed veg curry"],
            ["Poha with peanuts", "Dal khichdi", "Soya chunks curry"],
            ["Paratha with curd", "Veg fried rice", "Methi dal with salad"],
            ["Upma with nuts", "Chole rice", "Paneer tikka with salad"],
            ["Multigrain toast", "Vegetable pasta", "Dal tadka & rice"],
        ],
        "non_vegetarian": [
            ["Boiled eggs", "Grilled chicken with brown rice", "Fish curry & veggies"],
            ["Omelette & toast", "Chicken biryani", "Egg curry & roti"],
            ["Smoothie & nuts", "Tuna salad wrap", "Prawn rice bowl"],
            ["Scrambled eggs", "Chicken soup & bread", "Grilled fish & salad"],
            ["Egg sandwich", "Chicken pulao", "Fish tikka & chapati"],
            ["Protein shake", "Egg fried rice", "Chicken curry & rice"],
            ["Boiled eggs", "Grilled chicken wrap", "Fish curry & brown rice"],
        ],
        "vegan": [
            ["Almond smoothie", "Tofu rice bowl", "Lentil soup & salad"],
            ["Fruit bowl", "Chickpea wrap", "Tofu curry & quinoa"],
            ["Oatmeal with nuts", "Veg burrito", "Lentil dal & rice"],
            ["Vegan pancakes", "Veg curry bowl", "Tofu stir fry"],
            ["Avocado toast", "Vegan pasta", "Quinoa salad bowl"],
            ["Green smoothie", "Chickpea salad", "Vegan curry & roti"],
            ["Nuts & fruits", "Tofu burger", "Lentil rice bowl"],
        ]
    }

    week_plan = []
    meals = meal_options.get(diet_type, meal_options["vegetarian"])
    for i in range(7):
        week_plan.append({
            "day": f"Day {i+1}",
            "breakfast": meals[i][0],
            "lunch": meals[i][1],
            "dinner": meals[i][2],
        })

    return {
        "name": name,
        "bmi": bmi,
        "bmi_status": bmi_status,
        "calories": calories,
        "goal": goal,
        "diet_type": diet_type,
        "week_plan": week_plan
    }

# ----------------------------
# Routes
# ----------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/planner', methods=['GET', 'POST'])
def planner():
    if request.method == 'POST':
        name = request.form['name']
        age = int(request.form['age'])
        gender = request.form['gender']
        height = float(request.form['height'])
        weight = float(request.form['weight'])
        goal = request.form['goal']
        activity = request.form['activity']
        diet_type = request.form['diet_type']

        rec = ai_diet_recommendation(name, gender, age, height, weight, goal, activity, diet_type)
        data = load_data()
        data.append(rec)
        save_data(data)

        return render_template('planner.html', rec=rec)
    return render_template('planner.html', rec=None)

@app.route('/dashboard')
def dashboard():
    data = load_data()
    return render_template('dashboard.html', records=data)

if __name__ == '__main__':
    app.run(debug=True)
