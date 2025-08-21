# backend.py
import psycopg2
from datetime import date, timedelta

# NOTE: Replace with your actual database credentials
DB_NAME = "Fitness tracker"
DB_USER = "postgres"
DB_PASS = "Sakshi@299"
DB_HOST = "localhost"

def get_connection():
    """Establishes a connection to the PostgreSQL database."""
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
    return conn

# --- User Profile CRUD ---
def create_user(name, email, weight):
    """Creates a new user and returns their user_id."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO users (name, email, weight) VALUES (%s, %s, %s) RETURNING user_id;", (name, email, weight))
        user_id = cur.fetchone()[0]
        conn.commit()
        return user_id
    except psycopg2.IntegrityError:
        conn.rollback()
        return None
    finally:
        cur.close()
        conn.close()

def read_user(user_id):
    """Reads a user's profile by user_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id = %s;", (user_id,))
    user_data = cur.fetchone()
    cur.close()
    conn.close()
    return user_data

def update_user(user_id, name, email, weight):
    """Updates an existing user's profile."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET name = %s, email = %s, weight = %s WHERE user_id = %s;", (name, email, weight, user_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_user(user_id):
    """Deletes a user and all associated data."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE user_id = %s;", (user_id,))
    conn.commit()
    cur.close()
    conn.close()

# --- Friends Management ---
def add_friend(user_id, friend_id):
    """Adds a friend connection. Returns True if successful, False otherwise."""
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO friends (user_id, friend_id) VALUES (%s, %s);", (user_id, friend_id))
        cur.execute("INSERT INTO friends (user_id, friend_id) VALUES (%s, %s);", (friend_id, user_id))
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False
    finally:
        cur.close()
        conn.close()

def read_friends(user_id):
    """Retrieves a list of friend IDs and names for a user."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT u.user_id, u.name FROM users u JOIN friends f ON u.user_id = f.friend_id WHERE f.user_id = %s;", (user_id,))
    friends = cur.fetchall()
    cur.close()
    conn.close()
    return friends

def remove_friend(user_id, friend_id):
    """Removes a friend connection."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM friends WHERE (user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s);", (user_id, friend_id, friend_id, user_id))
    conn.commit()
    cur.close()
    conn.close()

# --- Workout and Exercise Tracking CRUD ---
def create_workout(user_id, workout_date, duration):
    """Creates a new workout and returns the workout_id."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO workouts (user_id, workout_date, duration) VALUES (%s, %s, %s) RETURNING workout_id;", (user_id, workout_date, duration))
    workout_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return workout_id

def read_workouts(user_id):
    """Reads a user's workout history."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workouts WHERE user_id = %s ORDER BY workout_date DESC;", (user_id,))
    workouts = cur.fetchall()
    cur.close()
    conn.close()
    return workouts

def update_workout(workout_id, workout_date, duration):
    """Updates an existing workout."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE workouts SET workout_date = %s, duration = %s WHERE workout_id = %s;", (workout_id, workout_date, duration))
    conn.commit()
    cur.close()
    conn.close()

def delete_workout(workout_id):
    """Deletes a workout and its associated exercises."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM exercises WHERE workout_id = %s;", (workout_id,))
    cur.execute("DELETE FROM workouts WHERE workout_id = %s;", (workout_id,))
    conn.commit()
    cur.close()
    conn.close()

def create_exercise(workout_id, name, sets, reps, weight_lifted):
    """Adds a new exercise to a specific workout."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO exercises (workout_id, name, sets, reps, weight_lifted) VALUES (%s, %s, %s, %s, %s);", (workout_id, name, sets, reps, weight_lifted))
    conn.commit()
    cur.close()
    conn.close()

def read_exercises(workout_id):
    """Reads all exercises for a specific workout."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM exercises WHERE workout_id = %s;", (workout_id,))
    exercises = cur.fetchall()
    cur.close()
    conn.close()
    return exercises

# --- Goal Setting CRUD ---
def create_goal(user_id, description, target_value):
    """Creates a new goal for a user."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO goals (user_id, description, target_value) VALUES (%s, %s, %s);", (user_id, description, target_value))
    conn.commit()
    cur.close()
    conn.close()

def read_goals(user_id):
    """Reads all goals for a user."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM goals WHERE user_id = %s;", (user_id,))
    goals = cur.fetchall()
    cur.close()
    conn.close()
    return goals

def update_goal(goal_id, current_value):
    """Updates the current value of a goal."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE goals SET current_value = %s WHERE goal_id = %s;", (current_value, goal_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_goal(goal_id):
    """Deletes a goal."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM goals WHERE goal_id = %s;", (goal_id,))
    conn.commit()
    cur.close()
    conn.close()

# --- Business Insights Queries ---
def get_leaderboard(user_id):
    """
    Generates a leaderboard of a user and their friends based on total workout duration last week.
    Returns a list of tuples (name, total_duration).
    """
    conn = get_connection()
    cur = conn.cursor()
    today = date.today()
    last_week_start = today - timedelta(days=7)
    
    query = """
        SELECT u.name, SUM(w.duration) as total_duration
        FROM users u
        JOIN workouts w ON u.user_id = w.user_id
        WHERE u.user_id = %s OR u.user_id IN (SELECT friend_id FROM friends WHERE user_id = %s)
        AND w.workout_date >= %s
        GROUP BY u.name
        ORDER BY total_duration DESC;
    """
    cur.execute(query, (user_id, user_id, last_week_start))
    leaderboard = cur.fetchall()
    cur.close()
    conn.close()
    return leaderboard

def get_user_stats(user_id):
    """Retrieves a user's overall fitness statistics."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM workouts WHERE user_id = %s;", (user_id,))
    total_workouts = cur.fetchone()[0]

    cur.execute("SELECT AVG(duration) FROM workouts WHERE user_id = %s;", (user_id,))
    avg_duration = cur.fetchone()[0]

    cur.execute("""
        SELECT e.name, MAX(e.weight_lifted) 
        FROM exercises e JOIN workouts w ON e.workout_id = w.workout_id 
        WHERE w.user_id = %s GROUP BY e.name;
    """, (user_id,))
    max_weights = cur.fetchall()

    cur.execute("""
        SELECT e.name, MIN(e.weight_lifted) 
        FROM exercises e JOIN workouts w ON e.workout_id = w.workout_id 
        WHERE w.user_id = %s GROUP BY e.name;
    """, (user_id,))
    min_weights = cur.fetchall()
    
    cur.close()
    conn.close()
    return total_workouts, avg_duration, max_weights, min_weights