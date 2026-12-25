
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
import pickle
import pandas as pd
import sqlite3
import os

from werkzeug.security import generate_password_hash, check_password_hash

# Project folders
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, '..', 'frontend')

# Flask configuration
app = Flask(
    __name__,
    template_folder=os.path.join(FRONTEND_DIR, 'templates'),
    static_folder=os.path.join(FRONTEND_DIR, 'static')
)

app.secret_key = os.environ.get(
    'FLASK_SECRET_KEY',
    'local-development-secret-key'
)

# Database path
DB_PATH = os.path.join(BASE_DIR, 'users.db')


# Create database and users table
def create_database():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


create_database()


# Load recipe recommendation model
model_path = os.path.join(BASE_DIR, 'model', 'recipe_model.pkl')

with open(model_path, 'rb') as file:
    recipe_model = pickle.load(file)

model, vectorizer, data = recipe_model


# Welcome page
@app.route('/')
def welcome():
    return render_template('welcome.html')


# Signup page
@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        if not name or not email or not password:
            return "Please fill in all fields."

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DB_PATH)

            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )

            conn.commit()
            conn.close()

            flash('Account created successfully! Please login.')
            return redirect(url_for('login'))

        except sqlite3.IntegrityError:
            return "This email is already registered."

    return render_template('signup.html')


# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email')
        password = request.form.get('password')

        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user['password'], password):

            session.clear()
            session['user_id'] = user['id']
            session['user_name'] = user['name']

            return redirect(url_for('home'))

        return "Invalid email or password."

    return render_template('login.html')


# Protected recipe home page
@app.route('/home')
def home():

    if 'user_id' not in session:
        return redirect(url_for('login'))

    return render_template('index.html')


# Logout
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('welcome'))


# Recipe recommendation API
@app.route('/recommend', methods=['POST'])
def recommend():

    if 'user_id' not in session:
        return jsonify({'error': 'Please login first'}), 401

    request_data = request.get_json(silent=True) or {}
    user_input = request_data.get('ingredients')

    if not user_input:
        return jsonify({'error': 'No ingredients provided'}), 400

    input_vector = vectorizer.transform([user_input])

    distances, indices = model.kneighbors(
        input_vector,
        n_neighbors=5
    )

    recommended_recipes = data.iloc[indices[0]]

    recommendations = recommended_recipes.to_dict(orient='records')

    return jsonify(recommendations)


if __name__ == '__main__':
    app.run(debug=True)
