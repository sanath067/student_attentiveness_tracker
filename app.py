from flask import Flask, render_template, request, redirect, url_for, session, flash
import click
import secrets
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime, timedelta

app = Flask(__name__)
# Without SECRET_KEY a random key is used, so users are logged out when the app restarts
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_hex(32)

DATABASE = 'database.db'

# Initialize the database
def init_db():
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                is_admin INTEGER DEFAULT 0
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                activity TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        conn.commit()

# Create an admin account: flask --app app create-admin
@app.cli.command('create-admin')
@click.option('--username', prompt=True)
@click.password_option()
def create_admin(username, password):
    """Create an admin account."""
    init_db()
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.execute("INSERT INTO users (username, password, is_admin) VALUES (?, ?, 1)",
                         (username, generate_password_hash(password)))
    except sqlite3.IntegrityError:
        raise click.ClickException('Username already exists.')
    click.echo(f'Admin account {username} created.')

# Helper function to log activity
def log_activity(user_id, activity):
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO activity_log (user_id, activity) VALUES (?, ?)", (user_id, activity))
        conn.commit()

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        try:
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
                conn.commit()
                flash("Registration successful! Please log in.")
                return redirect(url_for('home'))
        except sqlite3.IntegrityError:
            flash("Username already exists.")
    return render_template('register.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        if user and check_password_hash(user[2], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['is_admin'] = user[3]
            log_activity(user[0], "Logged in")
            if not user[3]:
                # main.py reads this file to know which student to monitor
                with open('session.txt', 'w') as file:
                    file.write(str(user[0]))
            return redirect(url_for('admin' if user[3] else 'profile'))
        flash("Invalid username or password.")
    return redirect(url_for('home'))

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    log_activity(session['user_id'], "Viewed profile")
    return render_template('profile.html', username=session['username'])

@app.route('/attend')
def attend():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    log_activity(session['user_id'], "Class Attended")
    return render_template('profile.html', username=session['username'])

@app.route('/admin')
def admin():
    if 'is_admin' in session and session['is_admin']:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, username FROM users")
            users = cursor.fetchall()
        return render_template('admin.html', users=users)
    return redirect(url_for('home'))

@app.route('/activity_log')
def activity_log():
    if 'is_admin' in session and session['is_admin']:
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT a.id, u.username, a.activity, a.timestamp
                FROM activity_log a
                JOIN users u ON a.user_id = u.id
                ORDER BY a.timestamp DESC
            ''')
            logs = cursor.fetchall()
        return render_template('activity_log.html', logs=logs)
    return redirect(url_for('home'))

# States logged by main.py. A state lasts until the next state is logged.
STATES = ('Active', 'distracted', 'looking_away', 'asleep', 'absent')

# Add up the time spent in each state
def state_durations(events):
    durations = {state: timedelta() for state in STATES}
    current, since = None, None
    for activity, timestamp in events:
        time = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        # If a session did not end properly, the length of its last state is unknown
        if current in durations and activity != 'Session started':
            durations[current] += time - since
        current, since = activity, time
    return durations

@app.route('/sessionview/<int:id>')
def seesionview(id):
    if 'is_admin' in session and session['is_admin']:
        activities = STATES + ('Session started', 'Session ended')
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT activity, timestamp
                FROM activity_log
                WHERE user_id = ? AND activity IN ({', '.join('?' * len(activities))})
                ORDER BY id
            """, (id, *activities))
            durations = state_durations(cursor.fetchall())
        return render_template('sessionview.html', at=durations['Active'], lat=durations['looking_away'],
                               dt=durations['distracted'], ast=durations['asleep'], abt=durations['absent'])
    return redirect(url_for('home'))

@app.route('/logout')
def logout():
    if 'user_id' in session:
        log_activity(session['user_id'], "Logged out")
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run()
