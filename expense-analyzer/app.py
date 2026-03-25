from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def create_table():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)")
    conn.commit()
    conn.close()

create_table()

# ---------- AI LOGIC ----------
def suggest_budget(budget, place):
    place_lower = place.lower()

    food = int(budget * 0.4)
    transport = int(budget * 0.2)
    entertainment = int(budget * 0.2)
    others = int(budget * 0.2)

    tips = []
    places = []

    if "goa" in place_lower:
        tips.append("Enjoy beaches 🏖️")
        places = ["Baga Beach", "Calangute Beach", "Anjuna Beach", "Fort Aguada"]

    elif "hyderabad" in place_lower:
        tips.append("Enjoy food 🍽️")
        places = ["Charminar", "Golconda Fort", "Ramoji Film City"]

    elif "tirupati" in place_lower:
        tips.append("Temple visit 🙏")
        places = ["Tirumala Temple", "Akasa Ganga"]

    else:
        tips.append("Balanced trip 💡")
        places = ["City Park", "Museum"]

    return food, transport, entertainment, others, tips, place, places

# ---------- ROUTES ----------

@app.route('/')
def home():
    return redirect('/login')

# LOGIN
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u,p))
        data = cur.fetchone()
        conn.close()

        if data:
            session['user'] = u
            return redirect('/budget')
        else:
            return "Invalid Login ❌"

    return render_template('login.html')

# REGISTER
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']

        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users VALUES (?,?)", (u,p))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')

# BUDGET PAGE
@app.route('/budget', methods=['GET','POST'])
def budget():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        budget = int(request.form['budget'])
        place = request.form['place']

        food, transport, entertainment, others, tips, place, places = suggest_budget(budget, place)

        return render_template('result.html',
                               food=food,
                               transport=transport,
                               entertainment=entertainment,
                               others=others,
                               tips=tips,
                               place=place,
                               places=places)

    return render_template('budget.html')

# LOGOUT
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True)