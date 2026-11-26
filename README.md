# Smart Diet Plan & Nutrition Management System

A full-stack web app for planning meals, tracking daily food intake, and monitoring progress toward personal nutrition goals.

Calorie and macro figures are estimates for general wellness and education. They are not medical advice. Consult a doctor or registered dietitian for medical conditions or special dietary needs.

## Features

- Account signup and login with JWT authentication
- Daily calorie and macro targets based on age, sex, height, weight, activity level, and goal (lose, maintain, or gain weight)
- Food database with common Indian foods and approximate nutrition values
- Meal logging by breakfast, lunch, dinner, and snack
- "Today's meals" list showing exactly what was eaten
- Daily progress with a calorie ring and macro bar chart
- Each user sees only their own data

## Tech Stack

- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Backend:** Python, FastAPI, SQLAlchemy, Pydantic
- **Auth:** JWT tokens, bcrypt password hashing
- **Database:** PostgreSQL (hosted on Neon)

## Project Structure

```
diet app/
├── backend/
│   ├── main.py          # API routes
│   ├── auth.py          # Password hashing and JWT login
│   ├── database.py      # Database connection
│   ├── models.py        # Database tables
│   ├── schemas.py       # Request validation
│   ├── nutrition.py     # Calorie and macro estimates
│   └── seed_foods.py    # Loads the starter food list
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── requirements.txt
```

## Setup (Windows, PowerShell)

1. **Install Python 3.11 or newer** and Git.

2. **Create a virtual environment** in the main `diet app` folder:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install the dependencies:**

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. **Set up the database.** Create a PostgreSQL database (locally or on Neon) and set the connection string in `backend\database.py`. Use the `postgresql+psycopg2://` prefix.

5. **Load the food list:**

   ```powershell
   cd backend
   python seed_foods.py
   ```

## Running the App

Run the backend and frontend in two separate PowerShell windows.

**Backend** (window 1):

```powershell
cd backend
uvicorn main:app --reload
```

**Frontend** (window 2):

```powershell
cd frontend
python -m http.server 5500
```

Then open:

- `http://127.0.0.1:5500` for the web app
- `http://127.0.0.1:8000/docs` for the interactive API documentation

## API Overview

| Method | Route | Purpose |
|--------|-------|---------|
| POST | `/auth/signup` | Create an account and receive a token |
| POST | `/auth/login` | Log in and receive a token |
| GET | `/me` | Your profile and targets |
| GET | `/foods` | List of available foods |
| POST | `/logs` | Log a food for a meal |
| GET | `/logs/{log_date}` | Your meals for a date |
| GET | `/summary/{log_date}` | Calories and macros consumed vs. targets for a date |

Protected routes need the header `Authorization: Bearer <token>`. The `/docs` page has an **Authorize** button for this.

## Security Notes

- Passwords are hashed with bcrypt. They are never stored in plain text.
- Do not commit real database passwords or the `SECRET_KEY` to GitHub. Use environment variables before deploying.
- The app currently allows requests from any origin (`allow_origins=["*"]`). Restrict this to your frontend's address before deployment.

## Roadmap

- [x] Login and signup
- [x] Meal logging and daily summary
- [x] Today's meals list
- [ ] Weight history and progress chart
- [ ] Shopping list from meal plans
- [ ] Food alternatives
- [ ] Admin module for managing foods and recipes
- [ ] Deployment to AWS EC2

## Future Improvements

- Move the database URL and secret key into environment variables
- Add automated tests for the calorie formulas and auth routes