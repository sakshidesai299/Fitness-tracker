# Fitness-tracker
Personal Fitness Tracker
A personal fitness tracker application built with Python, Streamlit, and PostgreSQL to help users track their fitness activities, set goals, and connect with friends.

🚀 Features
User Profile: Create, view, and update your personal profile details.

Workout Tracking: Log new workouts with details on date, duration, and individual exercises (sets, reps, weight).

Social Connection: Add friends using their User ID to see their progress.

Leaderboard: View a dynamic leaderboard that ranks you and your friends based on total workout duration for the current week.

Goal Setting: Set and track personal fitness goals.

Business Insights: Get key statistics on your fitness journey using a dedicated dashboard with metrics like total workouts, average duration, and personal records.

💻 Technology Stack
Frontend: Streamlit

Backend: Python 3

Database: PostgreSQL

Database Connector: psycopg2

⚙️ Getting Started
Prerequisites
You'll need to have Python and PostgreSQL installed on your system.

Installation
Clone the repository:

Bash

git clone https://your-repository-url.git
cd your-repo-name
Install Python dependencies:

Bash

pip install streamlit psycopg2-binary pandas
🐘 Database Setup
Connect to your PostgreSQL database (e.g., via psql or a client like DBeaver/pgAdmin).

Create the database you will use for the application.

Run the following SQL commands to set up the necessary tables:

SQL

CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    weight NUMERIC
);

CREATE TABLE friends (
    user_id INTEGER REFERENCES users(user_id),
    friend_id INTEGER REFERENCES users(user_id),
    PRIMARY KEY (user_id, friend_id)
);

CREATE TABLE workouts (
    workout_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(user_id),
    workout_date DATE NOT NULL,
    duration INTEGER NOT NULL
);

CREATE TABLE exercises (
    exercise_id SERIAL PRIMARY KEY,
    workout_id INTEGER REFERENCES workouts(workout_id),
    name VARCHAR(255) NOT NULL,
    sets INTEGER NOT NULL,
    reps INTEGER NOT NULL,
    weight_lifted NUMERIC
);

CREATE TABLE goals (
    goal_id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(user_id),
    description TEXT NOT NULL,
    target_value INTEGER NOT NULL,
    current_value INTEGER DEFAULT 0
);
Update backend.py: Open the backend.py file and change the database connection variables (DB_NAME, DB_USER, DB_PASS, DB_HOST) to match your PostgreSQL setup.

🚀 Running the Application
Once the database is set up and the files are configured, you can launch the Streamlit application from your terminal:

Bash

streamlit run frontend.py
The application will open in your web browser.

📁 File Structure
frontend.py: Contains the Streamlit code for the user interface. It handles all visual components and user interactions.

backend.py: Houses all the business logic and database functions. It connects to the PostgreSQL database and executes all CRUD operations and analytics queries.
