from flask import Flask, render_template, request, redirect, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secretkey'

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="harika@123",  # Replace with your MySQL root password
    database="online_voting"
)

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        cursor = db.cursor()
        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Username already exists!", "danger")
            return redirect('/register')

        cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
        db.commit()
        cursor.close()

        flash("Registration successful!", "success")
        return redirect('/login')

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT id, password FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            flash("Login successful!", "success")
            return redirect('/vote')
        else:
            flash("Invalid credentials!", "danger")

    return render_template('login.html')

# Voting Page
@app.route('/vote', methods=['GET', 'POST'])
def vote():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        candidate = request.form['candidate']
        
        cursor = db.cursor()
        cursor.execute("SELECT id FROM votes WHERE voter_id = %s", (session['user_id'],))
        existing_vote = cursor.fetchone()

        if existing_vote:
            flash("You have already voted!", "warning")
        else:
            cursor.execute("INSERT INTO votes (voter_id, candidate) VALUES (%s, %s)", (session['user_id'], candidate))
            db.commit()
            flash("Vote submitted successfully!", "success")

        cursor.close()
        return redirect('/vote')

    return render_template('vote.html')

# Results Page
@app.route('/results')
def results():
    cursor = db.cursor()
    cursor.execute("SELECT candidate, COUNT(*) AS votes FROM votes GROUP BY candidate")
    results = cursor.fetchall()
    cursor.close()
    
    return render_template('results.html', results=results)

# Logout
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash("Logged out.", "info")
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
