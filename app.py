from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, login_user, LoginManager, login_required, logout_user, current_user
import os
import pandas as pd
from analysis import analyze_data
from visualization import plot_analysis

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User Model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Load and process Uber dataset
def load_and_process_data():
    """Loads and processes the Uber dataset."""
    dataset_path = r'C:\Users\DELL\OneDrive\Documents\Desktop\uberzip\uber\datasets\UberDataset.csv'
    
    if not os.path.exists(dataset_path):
        print("❌ ERROR: Dataset not found!")
        return

    df = pd.read_csv(dataset_path)
    
    # Ensure 'START_DATE' column exists
    if "START_DATE" not in df.columns:
        print("❌ ERROR: 'START_DATE' column missing! Cannot create 'Month' column.")
        return
    
    # Convert 'START_DATE' to datetime format
    df['START_DATE'] = pd.to_datetime(df['START_DATE'], errors='coerce')
    
    # Create 'Month' column
    df["Month"] = df["START_DATE"].dt.month_name()
    
    # Debugging: Print the first few rows
    print(df[["START_DATE", "Month"]].head())
    
    # Check if 'Month' column exists now
    if "Month" not in df.columns or df["Month"].isna().all():
        print("❌ ERROR: 'Month' column could not be created.")
        return
    
    # Perform analysis
    hourly_trips, daily_trips, weekday_trips = analyze_data(df)
    
    # Compute Monthly Trip Counts
    monthly_trips = df.groupby("Month").size().reindex(
        ["January", "February", "March", "April", "May", "June", 
         "July", "August", "September", "October", "November", "December"], fill_value=0)
    
    # Calculate Trip Duration (if END_DATE is available)
    trip_durations = None
    if "END_DATE" in df.columns:
        df["END_DATE"] = pd.to_datetime(df["END_DATE"], errors='coerce')
        df["Trip_Duration"] = (df["END_DATE"] - df["START_DATE"]).dt.total_seconds() / 60
        trip_durations = df["Trip_Duration"].dropna()
        trip_durations = trip_durations[trip_durations < 300]  # Removing extremely long trips (>5 hrs)
    
    # Calculate Purpose Counts
    purpose_counts = df['PURPOSE'].value_counts() if 'PURPOSE' in df.columns else None
    
    print("✅ Monthly trips calculated successfully!")
    
    # Generate plots
    plot_analysis(hourly_trips, daily_trips, weekday_trips, monthly_trips, trip_durations, purpose_counts)

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard Page with Graphs"""
    return render_template('dashboard.html', user=current_user, 
                           hourly_img="static/hourly_trips.png",
                           daily_img="static/daily_trips.png",
                           weekday_img="static/weekday_trips.png",
                           monthly_img="static/monthly_trips.png",
                           duration_img="static/trip_durations.png",
                           purpose_pie_img="static/trip_purpose_pie.html",
                           monthly_pie_img="static/monthly_trip_pie.html")

@app.route('/')
def home():
    """Home Page"""
    return render_template('home.html', user=current_user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login Page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials, try again.", "danger")
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup Page"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        flash("Signup successful! Please login.", "success")
        return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    """Logout"""
    logout_user()
    flash("Logged out successfully!", "success")
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    if not os.path.exists('static'):
        os.makedirs('static')
    
    load_and_process_data()
    
    app.run(debug=True)
