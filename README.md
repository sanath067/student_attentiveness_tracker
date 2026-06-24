# Online Class Attention Tracker

A computer vision–based system that monitors student attentiveness during online classes. It uses webcam-based facial landmark detection to track eye closure, gaze, and head pose in real time, computing a live attention score. A Flask web app handles user authentication, student profiles, and an admin dashboard for reviewing activity and attentiveness logs.

## Features

- **Real-time attention scoring** — tracks eye aspect ratio, gaze direction, and head pose using `dlib`'s 68-point facial landmark model to detect distraction or drowsiness
- **Google Meet session verification** — uses Selenium and image comparison (SSIM) to confirm an active Meet session is running
- **User authentication** — registration and login with hashed passwords
- **Student profile & session view** — students can view their own attentiveness history
- **Admin dashboard** — view all users, their activity logs, and attention session summaries
- **Activity logging** — logs events like login, profile views, and class attendance to a database

## Tech Stack

- **Backend:** Python, Flask
- **Computer Vision:** OpenCV, dlib, NumPy
- **Browser Automation:** Selenium, webdriver-manager
- **Database:** SQLite
- **Frontend:** HTML, CSS (Jinja2 templates)

## Project Structure

```
.
├── app.py                          # Flask web app (auth, dashboard, routes)
├── main.py                         # Real-time attention detection (webcam)
├── Attention_Scorer_Module.py      # Computes attention score from eye/head data
├── Eye_Dector_Module.py            # Eye aspect ratio & gaze detection
├── Pose_Estimation_Module.py       # Head pose estimation
├── Utils.py                        # Shared helper functions
├── findmeet.py                     # SSIM-based image comparison utility
├── gmeetcheck.py                   # Checks for an active Google Meet tab
├── grabscreen.py                   # Screen capture utility
├── templates/                      # HTML templates (login, admin, profile, etc.)
├── static/                         # CSS and static assets
└── predictor/                      # Place the dlib facial landmark model here
```

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
```

### 2. Install dependencies
```bash
pip install flask opencv-python dlib numpy selenium webdriver-manager scikit-image werkzeug
```

### 3. Download the facial landmark model
This project requires dlib's pretrained 68-point facial landmark model, which is **not included** in this repo due to its size (~96MB).

```bash
curl -L -o predictor/shape_predictor_68_face_landmarks.dat.bz2 \
  http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2
bzip2 -d predictor/shape_predictor_68_face_landmarks.dat.bz2
```

### 4. Run the Flask app
```bash
python app.py
```

### 5. Run the attention detector (separate terminal, requires a webcam)
```bash
python main.py
```

## Notes

- The SQLite database (`database.db`) is created automatically on first run and is not tracked in this repo.
- Default admin login is hardcoded as `admin` / `admin` — **change this before any real deployment.**
- Set a proper `SECRET_KEY` environment variable in production rather than relying on the default.

## Acknowledgements

The attention-scoring and facial landmark pipeline is adapted from open-source driver drowsiness/attention detection techniques, repurposed here for online classroom monitoring.
