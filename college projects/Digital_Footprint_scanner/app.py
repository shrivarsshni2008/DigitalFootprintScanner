from flask import Flask, render_template, request, redirect
import re

app = Flask(__name__)

# -------------------------------
# 🔹 MODULE 2: ANALYSIS & VALIDATION
# -------------------------------
def analysis_validation(user_input, input_type):
    result = {
        "length": len(user_input),
        "upper": any(c.isupper() for c in user_input),
        "lower": any(c.islower() for c in user_input),
        "digit": any(c.isdigit() for c in user_input),
        "special": any(not c.isalnum() for c in user_input),
        "valid": False
    }

    if input_type == "username":
        pattern = r"^[a-zA-Z0-9_]{5,15}$"
    elif input_type == "email":
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    elif input_type == "password":
        pattern = r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%#?&]).{8,}$"
    else:
        pattern = r".*"

    result["valid"] = bool(re.match(pattern, user_input))
    return result


# -------------------------------
# 🔹 MODULE 3: RISK CLASSIFICATION
# -------------------------------
def risk_classification(analysis):
    score = 0

    if analysis["length"] >= 8:
        score += 20
    if analysis["upper"]:
        score += 20
    if analysis["lower"]:
        score += 20
    if analysis["digit"]:
        score += 20
    if analysis["special"]:
        score += 20

    if score >= 80:
        level = "LOW"
    elif score >= 50:
        level = "MEDIUM"
    else:
        level = "HIGH"

    return score, level


# -------------------------------
# 🔹 MODULE 5: REASON & GENERATION
# -------------------------------
def reason_generation(analysis, user_input):
    reasons = []

    if analysis["length"] < 8:
        reasons.append("Length is too short")
    if not analysis["upper"]:
        reasons.append("Missing uppercase letter")
    if not analysis["lower"]:
        reasons.append("Missing lowercase letter")
    if not analysis["digit"]:
        reasons.append("Missing digit")
    if not analysis["special"]:
        reasons.append("Missing special character")

    generated = [
        user_input.split('@')[0] + "123@gmail.com",
        user_input.split('@')[0].capitalize() + "_2026@gmail.com",
        user_input.split('@')[0] + "_secure@gmail.com",
    ]

    return reasons, generated


# -------------------------------
# 🔹 HISTORY STORAGE
# -------------------------------
history = []

def save_history(input_type, value, score, level):
    history.append((input_type, value, score, level))


# -------------------------------
# 🔹 ROUTES
# -------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/result", methods=["POST"])
def result():
    input_type = request.form["type"]
    user_input = request.form["user_name"]

    analysis = analysis_validation(user_input, input_type)

    # ✅ FEATURE 2: INVALID INPUT HANDLING
    if not analysis["valid"]:
        return render_template(
            "result.html",
            input_type=input_type,
            user_input=user_input,
            score=0,
            level="INVALID INPUT",
            reasons=["Input format is invalid"],
            generated=[]
        )

    score, level = risk_classification(analysis)
    reasons, generated = reason_generation(analysis, user_input)

    save_history(input_type, user_input, score, level)

    return render_template(
        "result.html",
        input_type=input_type,
        user_input=user_input,
        score=score,
        level=level,
        reasons=reasons,
        generated=generated
    )


# ✅ FEATURE 1: HISTORY PAGE
@app.route("/history")
def show_history():
    return render_template("history.html", history=history)


# ✅ FEATURE 6: CLEAR HISTORY
@app.route("/clear_history")
def clear_history():
    history.clear()
    return redirect("/history")


# -------------------------------
# RUN APP
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)

