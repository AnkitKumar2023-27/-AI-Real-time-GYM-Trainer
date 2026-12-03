🏋️ AI Real-time GYM Trainer

An AI-powered virtual fitness coach that analyzes your workout in real time using your webcam. It detects body keypoints, counts repetitions, and gives instant feedback on your posture so you can train correctly and avoid injury.

Demo

<!-- Replace with a GIF or screenshot of the app running -->
📌 Table of Contents
Features
Tech Stack
How It Works
Project Structure
Installation
Usage
Supported Exercises
Future Improvements
Contributing
License
Author
✨ Features
🎥 Real-time pose detection from webcam input
🔢 Automatic rep and set counting
📐 Joint angle calculation for form analysis
💬 Live on-screen feedback (e.g. "Go lower", "Keep your back straight")
📊 Workout stats: reps, sets, and form accuracy
💻 Runs on a normal laptop, no special hardware needed
🛠️ Tech Stack
Area	Tools
Language	Python 3.9+
Computer Vision	OpenCV
Pose Estimation	MediaPipe Pose
Math / Data	NumPy
UI (optional)	Streamlit / Flask / React

Update this table to match what you actually used.

🧠 How It Works
Capture: the webcam streams video frames via OpenCV.
Detect: MediaPipe Pose finds 33 body landmarks (shoulders, elbows, hips, knees, ankles).
Calculate: joint angles are computed from three landmarks (e.g. shoulder–elbow–wrist for a bicep curl).
Decide: angle thresholds determine the exercise stage (up/down). A full down→up cycle counts as one rep.
Feedback: if the angle falls outside the safe range, a warning is displayed on screen.

Angle calculation example:

python
import numpy as np

def calculate_angle(a, b, c):
    """Angle at point b formed by points a, b, c (each is [x, y])."""
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = abs(np.degrees(radians))
    return 360 - angle if angle > 180 else angle
📁 Project Structure
ai-gym-trainer/
├── assets/            # demo GIF, screenshots
├── exercises/         # logic for each exercise
│   ├── squat.py
│   ├── pushup.py
│   └── bicep_curl.py
├── utils/
│   └── angles.py      # angle calculation helpers
├── main.py            # entry point
├── requirements.txt
└── README.md

Adjust to match your actual folders.

⚙️ Installation
bash
# 1. Clone the repository
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

Example requirements.txt:

opencv-python
mediapipe
numpy
▶️ Usage
bash
python main.py
Allow camera access when prompted.
Stand so your full body (or the working side) is visible to the camera.
Choose an exercise and start your reps.
Press q to quit.

Tips for best accuracy

Use good lighting and a plain background.
Place the camera at hip height, about 2 to 3 metres away.
Wear fitted clothing so joints are easier to detect.
🏃 Supported Exercises
Exercise	Joint tracked	Down angle	Up angle
Bicep Curl	Shoulder–Elbow–Wrist	~160°	~40°
Squat	Hip–Knee–Ankle	~170°	~90°
Push-up	Shoulder–Elbow–Wrist	~160°	~90°

Replace these values with the thresholds from your own code.

🔮 Future Improvements
[ ] More exercises and custom workout plans
[ ] Voice feedback
[ ] Workout history and progress tracking
[ ] Web or mobile app version
[ ] Support for multiple camera angles
🤝 Contributing

Contributions are welcome!

Fork the repo
Create a branch: git checkout -b feature/your-feature
Commit your changes: git commit -m "Add your feature"
Push: git push origin feature/your-feature
Open a Pull Request
📄 License

This project is licensed under the MIT License. See the LICENSE file for details.

👤 Author

Your Name

GitHub: @your-username
LinkedIn: your-profile

⭐ If you found this project useful, give it a star!