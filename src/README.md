# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- View active announcements
- Manage announcements as a signed-in teacher

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Run the application:

   ```
   python app.py
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET | `/activities` | Get activities with their details and current participant count |
| POST | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity |
| POST | `/auth/login` | Sign in with a JSON body containing `username` and `password`; sets an HTTP-only session cookie |
| GET | `/auth/check-session` | Return the teacher associated with the current session cookie |
| POST | `/auth/logout` | End the current teacher session |
| GET | `/announcements` | List announcements that are currently active |
| GET | `/announcements/manage` | List all announcements; requires a signed-in teacher |
| POST | `/announcements` | Create an announcement; requires a signed-in teacher |
| PUT | `/announcements/{announcement_id}` | Update an announcement; requires a signed-in teacher |
| DELETE | `/announcements/{announcement_id}` | Delete an announcement; requires a signed-in teacher |

Announcement create and update requests use a JSON body with `message`, required
`expiration_date` (`YYYY-MM-DD`), and optional `start_date` (`YYYY-MM-DD`).
The start date must be on or before the expiration date. Announcements are
visible on the home page from their start date through their expiration date.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Teachers** - Teacher accounts authenticate management actions.
3. **Announcements** - Message, optional start date, and required expiration date.

All application data is stored in MongoDB. An example announcement is inserted
when the announcements collection is empty.
