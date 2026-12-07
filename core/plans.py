from flask import Flask, render_template, request, redirect, session
from datetime import datetime, timedelta
from database import db

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

TRAINING_DAYS = {
    2: [0, 3],
    3: [0, 2, 4],
    4: [0, 1, 3, 4],
    5: [0, 1, 3, 4, 5],
    6: [0, 1, 2, 3, 4, 5]
}

WORKOUTS = [
    "Upper body strength",
    "Lower body strength",
    "Full body",
    "Upper body strength",
    "Lower body strength",
    "Full body",
    "Full body"
]

STARTER_EXERCISES = {
    "Upper body strength": [
        ("Bench press", 3, 10, 40),
        ("Lat pulldown", 3, 12, 35),
        ("Seated shoulder press", 3, 10, 12),
        ("Cable row", 3, 12, 30)
    ],
    "Lower body strength": [
        ("Squat", 3, 8, 50),
        ("Romanian deadlift", 3, 10, 40),
        ("Leg press", 3, 12, 80),
        ("Calf raise", 3, 15, 20)
    ],
    "Full body": [
        ("Deadlift", 3, 6, 60),
        ("Push up", 3, 12, 0),
        ("Goblet squat", 3, 10, 16),
        ("Dumbbell row", 3, 10, 14)
    ]
}

GOALS = ["Build strength", "Lose weight", "Improve fitness", "Feel balanced"]
EATING_PREFERENCES = ["Balanced", "High protein", "Vegetarian", "Vegan"]

DINNERS = {
    "Chicken & grain bowl": 620,
    "Salmon & roast vegetables": 580,
    "Veggie chilli": 540,
    "Tofu stir fry": 560
}


def getOrCreatePlan(userID):
    plan = db.getPlan(userID)

    if plan is None:
        db.createPlan(userID)

        for day in range(7):
            db.setExercises(userID, day, STARTER_EXERCISES[WORKOUTS[day]])

        plan = db.getPlan(userID)

    return plan


def getDay():
    """Gets the day from the url (?day=0 is Monday), defaults to today"""
    day = request.args.get("day", datetime.now().weekday(), type=int)

    if day < 0 or day > 6:
        day = 0

    return day


def registerPlans(app: Flask):
    @app.route("/plans")
    def plansPage():
        if 'user_id' not in session:
            return redirect('/login')

        userID = session['user_id']
        plan = getOrCreatePlan(userID)
        day = getDay()

        week = request.args.get("week", 1, type=int)
        if week < 1:
            week = 1
        if week > 4:
            week = 4

        today = datetime.now()
        monday = today - timedelta(days=today.weekday()) + timedelta(weeks=week - 1)
        sunday = monday + timedelta(days=6)

        if monday.month == sunday.month:
            weekLabel = f"{monday.day}–{sunday.day} {sunday.strftime('%B')}"
        else:
            weekLabel = f"{monday.day} {monday.strftime('%b')} – {sunday.day} {sunday.strftime('%b')}"

        trainingDays = TRAINING_DAYS[plan['sessions']]

        days = []
        for i in range(7):
            date = monday + timedelta(days=i)
            days.append({
                "label": f"{date.strftime('%a')} {date.day}",
                "type": "Training" if i in trainingDays else "Recovery"
            })

        meals = [
            {"time": "07:30", "type": "Breakfast", "name": "Berry overnight oats", "kcal": 420},
            {"time": "12:30", "type": "Lunch", "name": "Chickpea & quinoa salad", "kcal": 520},
            {"time": "19:30", "type": "Dinner", "name": plan['dinner_choice'], "kcal": DINNERS.get(plan['dinner_choice'], 600)},
            {"time": "Anytime", "type": "Snacks", "name": "Yoghurt, fruit & mixed nuts", "kcal": 640}
        ]

        return render_template(
            "plans.html",
            username=session.get('username', 'Guest'),
            plan=plan,
            week=week,
            week_label=weekLabel,
            days=days,
            day=day,
            day_name=DAY_NAMES[day],
            is_training=day in trainingDays,
            workout=WORKOUTS[day],
            exercises=db.getExercises(userID, day),
            meals=meals
        )

    @app.route("/plans/edit", methods=['GET', 'POST'])
    def editPlan():
        if 'user_id' not in session:
            return redirect('/login')

        userID = session['user_id']
        plan = getOrCreatePlan(userID)
        day = getDay()
        error = None

        if request.method == 'POST':
            names = request.form.getlist("exercise_name")
            sets = request.form.getlist("sets")
            reps = request.form.getlist("reps")
            weights = request.form.getlist("weight")

            try:
                exercises = []
                for i in range(len(names)):
                    if names[i].strip() == "":
                        continue # skip empty rows
                    exercises.append((names[i].strip(), int(sets[i]), int(reps[i]), float(weights[i] or 0)))

                data = {
                    "name": request.form.get("name") or plan['name'],
                    "goal": request.form.get("goal"),
                    "sessions": int(request.form.get("sessions")),
                    "eating_preference": request.form.get("eating_preference"),
                    "kcal_target": int(request.form.get("kcal_target")),
                    "dinner_choice": request.form.get("dinner_choice")
                }
            except ValueError:
                error = "Sets, reps, weight and daily energy target need to be numbers."

            if not error:
                db.updatePlan(userID, data)

                if day in TRAINING_DAYS[plan['sessions']]:
                    db.setExercises(userID, day, exercises)

                return redirect(f"/plans?day={day}")

        return render_template(
            "edit_plan.html",
            username=session.get('username', 'Guest'),
            plan=plan,
            day=day,
            day_name=DAY_NAMES[day],
            is_training=day in TRAINING_DAYS[plan['sessions']],
            workout=WORKOUTS[day],
            exercises=db.getExercises(userID, day),
            goals=GOALS,
            eating_preferences=EATING_PREFERENCES,
            dinners=DINNERS,
            session_options=TRAINING_DAYS.keys(),
            error=error
        )
