import plotly.express as px
import pandas as pd
import os

def plot_analysis(hourly_trips, daily_trips, weekday_trips, monthly_trips, trip_durations, purpose_counts):
    """Generate and save interactive Plotly charts as HTML files."""
    if not os.path.exists('static'):
        os.makedirs('static')

    # Hourly Trips Plot
    if hourly_trips is not None and not hourly_trips.empty:
        fig = px.bar(hourly_trips, x=hourly_trips.index, y=hourly_trips.values, 
                     labels={'x': "Hour of Day", 'y': "Number of Trips"},
                     title="Hourly Uber Trips", text=hourly_trips.values)
        fig.update_traces(textposition='outside', hoverinfo="x+y")  # Enables hover tooltips
        fig.write_html("static/hourly_trips.html")

    # Daily Trips Plot
    if daily_trips is not None and not daily_trips.empty:
        fig = px.line(daily_trips, x=daily_trips.index, y=daily_trips.values, 
                      labels={'x': "Date", 'y': "Number of Trips"},
                      title="Daily Uber Trips")
        fig.update_traces(hoverinfo="x+y")
        fig.write_html("static/daily_trips.html")

    # Weekday Trips Plot
    if weekday_trips is not None and not weekday_trips.empty:
        fig = px.bar(weekday_trips, x=weekday_trips.index, y=weekday_trips.values, 
                     labels={'x': "Day of Week", 'y': "Number of Trips"},
                     title="Uber Trips by Weekday")
        fig.update_traces(hoverinfo="x+y")
        fig.write_html("static/weekday_trips.html")

    # Monthly Trips Plot
    if monthly_trips is not None and not monthly_trips.empty:
        fig = px.bar(monthly_trips, x=monthly_trips.index, y=monthly_trips.values, 
                     labels={'x': "Month", 'y': "Number of Trips"},
                     title="Monthly Uber Trips")
        fig.update_traces(hoverinfo="x+y")
        fig.write_html("static/monthly_trips.html")

    # Trip Durations Histogram
    if trip_durations is not None and not trip_durations.empty:
        fig = px.histogram(trip_durations, nbins=30, labels={'x': "Trip Duration (Minutes)", 'y': "Count"},
                           title="Distribution of Trip Durations")
        fig.update_traces(hoverinfo="x+y")
        fig.write_html("static/trip_durations.html")

    # Pie Chart for Trip Purposes
    if purpose_counts is not None and not purpose_counts.empty:
        fig = px.pie(purpose_counts, names=purpose_counts.index, values=purpose_counts.values, 
                     title="Trip Purpose Distribution")
        fig.write_html("static/trip_purpose_pie.html")

    # Pie Chart for Monthly Trip Distribution
    if monthly_trips is not None and not monthly_trips.empty:
        fig = px.pie(monthly_trips, names=monthly_trips.index, values=monthly_trips.values, 
                     title="Monthly Trip Distribution")
        fig.write_html("static/monthly_trip_pie.html")
