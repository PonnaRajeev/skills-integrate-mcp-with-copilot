"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# In-memory activity database
activities = {
    "Chess Club": {
        "description": "Learn strategies and compete in chess tournaments",
        "schedule": "Fridays, 3:30 PM - 5:00 PM",
        "days": ["Friday"],
        "category": "Academic",
        "max_participants": 12,
        "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
    },
    "Programming Class": {
        "description": "Learn programming fundamentals and build software projects",
        "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
        "days": ["Tuesday", "Thursday"],
        "category": "Academic",
        "max_participants": 20,
        "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
    },
    "Gym Class": {
        "description": "Physical education and sports activities",
        "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
        "days": ["Monday", "Wednesday", "Friday"],
        "category": "Sports",
        "max_participants": 30,
        "participants": ["john@mergington.edu", "olivia@mergington.edu"]
    },
    "Soccer Team": {
        "description": "Join the school soccer team and compete in matches",
        "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
        "days": ["Tuesday", "Thursday"],
        "category": "Sports",
        "max_participants": 22,
        "participants": ["liam@mergington.edu", "noah@mergington.edu"]
    },
    "Basketball Team": {
        "description": "Practice and play basketball with the school team",
        "schedule": "Wednesdays and Fridays, 3:30 PM - 5:00 PM",
        "days": ["Wednesday", "Friday"],
        "category": "Sports",
        "max_participants": 15,
        "participants": ["ava@mergington.edu", "mia@mergington.edu"]
    },
    "Art Club": {
        "description": "Explore your creativity through painting and drawing",
        "schedule": "Thursdays, 3:30 PM - 5:00 PM",
        "days": ["Thursday"],
        "category": "Arts",
        "max_participants": 15,
        "participants": ["amelia@mergington.edu", "harper@mergington.edu"]
    },
    "Drama Club": {
        "description": "Act, direct, and produce plays and performances",
        "schedule": "Mondays and Wednesdays, 4:00 PM - 5:30 PM",
        "days": ["Monday", "Wednesday"],
        "category": "Arts",
        "max_participants": 20,
        "participants": ["ella@mergington.edu", "scarlett@mergington.edu"]
    },
    "Math Club": {
        "description": "Solve challenging problems and participate in math competitions",
        "schedule": "Tuesdays, 3:30 PM - 4:30 PM",
        "days": ["Tuesday"],
        "category": "Academic",
        "max_participants": 10,
        "participants": ["james@mergington.edu", "benjamin@mergington.edu"]
    },
    "Debate Team": {
        "description": "Develop public speaking and argumentation skills",
        "schedule": "Fridays, 4:00 PM - 5:30 PM",
        "days": ["Friday"],
        "category": "Academic",
        "max_participants": 12,
        "participants": ["charlotte@mergington.edu", "henry@mergington.edu"]
    }
}

# First weekday used for sorting activities by their next meeting day
WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday",
                 "Thursday", "Friday", "Saturday", "Sunday"]


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.get("/activities/filter")
def filter_activities(
    search: str = Query("", description="Free-text search over name, description, and schedule"),
    category: str = Query("", description="Filter by category, e.g. Academic, Sports, Arts"),
    day: str = Query("", description="Filter by meeting weekday, e.g. Monday"),
    sort: str = Query("name", description="Sort by name, day, or availability"),
):
    """Return activities filtered, searched, and sorted by query parameters."""
    search_term = search.strip().lower()
    category_filter = category.strip().lower()
    day_filter = day.strip().capitalize()
    sort_key = sort.strip().lower()

    if sort_key not in ("name", "day", "availability"):
        raise HTTPException(status_code=400, detail="Invalid sort option. Use name, day, or availability.")

    results = []
    for name, details in activities.items():
        if search_term and search_term not in (
            name.lower()
            + " "
            + details["description"].lower()
            + " "
            + details["schedule"].lower()
        ):
            continue
        if category_filter and details["category"].lower() != category_filter:
            continue
        if day_filter and day_filter not in details["days"]:
            continue

        spots_left = details["max_participants"] - len(details["participants"])
        results.append({
            "name": name,
            "description": details["description"],
            "schedule": details["schedule"],
            "days": details["days"],
            "category": details["category"],
            "max_participants": details["max_participants"],
            "participants": details["participants"],
            "spots_left": spots_left,
        })

    if sort_key == "name":
        results.sort(key=lambda item: item["name"].lower())
    elif sort_key == "day":
        results.sort(key=lambda item: min(
            WEEKDAY_ORDER.index(d) for d in item["days"]
        ))
    elif sort_key == "availability":
        results.sort(key=lambda item: item["spots_left"], reverse=True)

    return results


@app.get("/activities/categories")
def get_categories():
    """Return the distinct activity categories for filter dropdowns."""
    return sorted({details["category"] for details in activities.values()})


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is not already signed up
    if email in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is already signed up"
        )

    # Add student
    activity["participants"].append(email)
    return {"message": f"Signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Get the specific activity
    activity = activities[activity_name]

    # Validate student is signed up
    if email not in activity["participants"]:
        raise HTTPException(
            status_code=400,
            detail="Student is not signed up for this activity"
        )

    # Remove student
    activity["participants"].remove(email)
    return {"message": f"Unregistered {email} from {activity_name}"}
