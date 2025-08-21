# frontend.py
import streamlit as st
import pandas as pd
from datetime import date
import backend

# --- Session State Management ---
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'page' not in st.session_state:
    st.session_state.page = "login"

# --- Page Navigation ---
def navigate_to(page_name):
    st.session_state.page = page_name

def render_page_header(title):
    st.title(title)
    if st.session_state.logged_in:
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            if st.button("My Profile"):
                navigate_to("profile")
        with col2:
            if st.button("Log Workout"):
                navigate_to("log_workout")
        with col3:
            if st.button("Leaderboard"):
                navigate_to("leaderboard")
        with col4:
            if st.button("Goals & Stats"):
                navigate_to("goals_and_stats")
        with col5:
            if st.button("Logout"):
                st.session_state.logged_in = False
                st.session_state.user_id = None
                st.success("You have been logged out.")
                st.experimental_rerun()
        st.write("---")

# --- Login Page ---
def login_page():
    st.title("Welcome to Your Personal Fitness Tracker")
    st.header("Login or Register")

    with st.form("login_form"):
        email = st.text_input("Email", key="login_email")
        st.write("Please enter your email to proceed.")
        submitted = st.form_submit_button("Login / Register")

        if submitted:
            user_data = backend.read_user_by_email(email)
            if user_data:
                st.session_state.user_id = user_data[0]
                st.session_state.logged_in = True
                st.session_state.name = user_data[1]
                st.success(f"Welcome back, {st.session_state.name}!")
                navigate_to("profile")
            else:
                st.warning("User not found. Please register.")
                navigate_to("register")

# --- Registration Page ---
def register_page():
    st.title("Register New User")
    st.write("Please provide your details to create a new account.")

    with st.form("register_form"):
        name = st.text_input("Name")
        email = st.text_input("Email")
        weight = st.number_input("Weight (kg)", min_value=1.0, format="%f")
        submitted = st.form_submit_button("Register")

        if submitted:
            user_id = backend.create_user(name, email, weight)
            if user_id:
                st.session_state.user_id = user_id
                st.session_state.logged_in = True
                st.session_state.name = name
                st.success(f"Registration successful! Welcome, {name}.")
                navigate_to("profile")
            else:
                st.error("Registration failed. Email may already be in use.")

# --- Profile Page ---
def profile_page():
    render_page_header(f"Profile for {st.session_state.name}")
    user_id = st.session_state.user_id
    user_data = backend.read_user(user_id)

    if user_data:
        st.subheader("Your Details")
        st.write(f"**Name:** {user_data[1]}")
        st.write(f"**Email:** {user_data[2]}")
        st.write(f"**Weight:** {user_data[3]} kg")

        st.subheader("Update Profile")
        with st.form("update_profile_form"):
            new_name = st.text_input("Name", value=user_data[1])
            new_email = st.text_input("Email", value=user_data[2])
            new_weight = st.number_input("Weight (kg)", value=float(user_data[3]), min_value=1.0, format="%f")
            submitted = st.form_submit_button("Update")
            if submitted:
                backend.update_user(user_id, new_name, new_email, new_weight)
                st.success("Profile updated successfully!")
                st.experimental_rerun()

        st.subheader("Manage Friends")
        friends_list = backend.read_friends(user_id)
        if friends_list:
            st.write("Current Friends:")
            df_friends = pd.DataFrame(friends_list, columns=["ID", "Name"])
            st.dataframe(df_friends, use_container_width=True)
        else:
            st.write("You have no friends yet.")
        
        with st.form("add_friend_form"):
            friend_id_input = st.number_input("Enter User ID to add as friend", min_value=1)
            add_button = st.form_submit_button("Add Friend")
            if add_button:
                if backend.read_user(friend_id_input):
                    success = backend.add_friend(user_id, friend_id_input)
                    if success:
                        st.success(f"Added friend with ID {friend_id_input}")
                        st.experimental_rerun()
                    else:
                        st.error("Friend could not be added. They might be your friend already.")
                else:
                    st.error("User ID not found.")

# --- Log Workout Page ---
def log_workout_page():
    render_page_header("Log a New Workout")
    user_id = st.session_state.user_id

    with st.form("log_workout_form"):
        st.subheader("Workout Details")
        workout_date = st.date_input("Date", value=date.today())
        duration = st.number_input("Duration (minutes)", min_value=1, value=30)
        
        st.subheader("Exercises")
        num_exercises = st.number_input("Number of exercises", min_value=1, value=1)
        exercises_data = []
        for i in range(num_exercises):
            st.write(f"**Exercise {i+1}**")
            exercise_name = st.text_input(f"Exercise Name", key=f"ex_name_{i}")
            sets = st.number_input(f"Sets", min_value=1, value=3, key=f"ex_sets_{i}")
            reps = st.number_input(f"Reps", min_value=1, value=10, key=f"ex_reps_{i}")
            weight = st.number_input(f"Weight Lifted (kg)", min_value=0.0, value=0.0, key=f"ex_weight_{i}")
            exercises_data.append({"name": exercise_name, "sets": sets, "reps": reps, "weight": weight})
        
        submitted = st.form_submit_button("Log Workout")
        
        if submitted:
            workout_id = backend.create_workout(user_id, workout_date, duration)
            if workout_id:
                for ex in exercises_data:
                    backend.create_exercise(workout_id, ex["name"], ex["sets"], ex["reps"], ex["weight"])
                st.success("Workout logged successfully!")
                st.balloons()
            else:
                st.error("Failed to log workout.")

# --- Leaderboard Page ---
def leaderboard_page():
    render_page_header("Friends Leaderboard")
    user_id = st.session_state.user_id
    
    st.subheader("Your Ranking (Total Workout Duration Last Week)")
    leaderboard_data = backend.get_leaderboard(user_id)
    if leaderboard_data:
        df_leaderboard = pd.DataFrame(leaderboard_data, columns=["Name", "Total Duration (min)"])
        st.dataframe(df_leaderboard, use_container_width=True)
    else:
        st.info("No workout data for you or your friends in the last week.")

# --- Goals & Stats Page ---
def goals_and_stats_page():
    render_page_header("Goals & Business Insights")
    user_id = st.session_state.user_id
    
    st.subheader("Your Goals")
    goals = backend.read_goals(user_id)
    if goals:
        for goal in goals:
            goal_id, _, description, target, current = goal
            progress = (current / target) * 100 if target > 0 else 0
            st.write(f"**{description}** (Target: {target}, Current: {current})")
            st.progress(min(progress / 100, 1.0))
            col1, col2 = st.columns(2)
            with col1:
                new_current = st.number_input("Update Current Value", key=f"update_goal_{goal_id}", min_value=0, value=current)
                if st.button("Update Goal", key=f"update_btn_{goal_id}"):
                    backend.update_goal(goal_id, new_current)
                    st.success("Goal updated!")
                    st.experimental_rerun()
            with col2:
                if st.button("Delete Goal", key=f"delete_btn_{goal_id}"):
                    backend.delete_goal(goal_id)
                    st.warning("Goal deleted.")
                    st.experimental_rerun()
    else:
        st.write("You have no goals set yet.")
    
    with st.form("set_goal_form"):
        st.subheader("Set a New Goal")
        description = st.text_input("Goal Description")
        target_value = st.number_input("Target Value", min_value=1)
        submitted = st.form_submit_button("Set Goal")
        if submitted:
            backend.create_goal(user_id, description, target_value)
            st.success("Goal set successfully!")
            st.experimental_rerun()

    st.header("Business Insights")
    st.write("Here are some insights based on your fitness data:")
    
    total_workouts, avg_duration, max_weights, min_weights = backend.get_user_stats(user_id)
    
    st.metric("Total Workouts Completed", total_workouts)
    st.metric("Average Workout Duration", f"{avg_duration:.2f} minutes" if avg_duration else "N/A")

    if max_weights:
        st.subheader("Top 5 Max Weights Lifted (by exercise)")
        df_max_weights = pd.DataFrame(max_weights, columns=["Exercise", "Max Weight (kg)"])
        st.dataframe(df_max_weights, use_container_width=True)

    if min_weights:
        st.subheader("Top 5 Min Weights Lifted (by exercise)")
        df_min_weights = pd.DataFrame(min_weights, columns=["Exercise", "Min Weight (kg)"])
        st.dataframe(df_min_weights, use_container_width=True)

# --- Main App Logic ---
if st.session_state.logged_in:
    if st.session_state.page == "profile":
        profile_page()
    elif st.session_state.page == "log_workout":
        log_workout_page()
    elif st.session_state.page == "leaderboard":
        leaderboard_page()
    elif st.session_state.page == "goals_and_stats":
        goals_and_stats_page()
    else:
        profile_page()
else:
    if st.session_state.page == "register":
        register_page()
    else:
        login_page()