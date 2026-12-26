# Online Class Attention Tracker

A computer vision–based system that monitors student attentiveness during online classes. It uses webcam-based facial landmark detection to track eye closure, gaze, and head pose in real time, computing a live attention score. A Flask web app handles user authentication, student profiles, and an admin dashboard for reviewing activity and attentiveness logs.

## Features

- **Real-time attention scoring** — tracks eye aspect ratio, gaze direction, and head pose using OpenCV's YuNet face detector and 68-point LBF facial landmark model to detect distraction or drowsiness
- **Google Meet session verification** — uses Selenium to check that the browser is in a Meet class
- **User authentication** — registration and login with hashed passwords
- **Student profile & session view** — students can view their own attentiveness history
- **Admin dashboard** — view all users, their activity logs, and attention session summaries
- **Activity logging** — logs events like login, profile views, and class attendance to a database

## Tech Stack

- **Backend:** Python, Flask
- **Computer Vision:** OpenCV, NumPy
- **Browser Automation:** Selenium, webdriver-manager
- **Database:** SQLite
- **Frontend:** HTML, CSS (Jinja2 templates)

## Project Structure

```
.
├── app.py                          # Flask web app (auth, dashboard, routes)
├── main.py                         # Real-time attention detection (webcam)
├── Attention_Scorer_Module.py      # Computes attention score from eye/head data
├── Face_Detector_Module.py         # Finds the face and its 68 keypoints
├── Eye_Dector_Module.py            # Eye aspect ratio & gaze detection
├── Pose_Estimation_Module.py       # Head pose estimation
├── Utils.py                        # Shared helper functions
├── download_model.py               # Downloads the face detection models
├── meet_url.py                     # Checks if a URL is a Google Meet class
├── findmeet.py                     # SSIM-based image comparison utility
├── gmeetcheck.py                   # Checks for an active Google Meet tab
├── grabscreen.py                   # Screen capture utility
├── templates/                      # HTML templates (login, admin, profile, etc.)
├── static/                         # CSS and static assets
├── predictor/                      # The face detection models are saved here
└── requirements.txt
```

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Download the face detection models
The pretrained models are **not included** in this repo due to their size (~55MB).

```bash
python download_model.py
```

### 4. Create an admin account
```bash
flask --app app create-admin
```

### 5. Run the Flask app
```bash
python app.py
```

Open http://127.0.0.1:5000, register a student account and log in.

### 6. Run the attention detector (separate terminal, requires a webcam and Chrome)
```bash
python main.py
```

It monitors the student who last logged in. Join a class in the Chrome window that opens. Press `q` in the video window to stop.

## Notes

- The SQLite database (`database.db`) is created automatically on first run and is not tracked in this repo.
- Session durations are only correct for sessions recorded by this version of `main.py`.
- Set the `SECRET_KEY` environment variable to keep users logged in when the app restarts.

## Acknowledgements

The attention-scoring and facial landmark pipeline is adapted from open-source driver drowsiness/attention detection techniques, repurposed here for online classroom monitoring.
