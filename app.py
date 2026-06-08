import sys
import os
import csv
import mediapipe as mp
from scipy.spatial import distance as dist

# ✅ Fix path
sys.path.append(os.path.join(os.getcwd(), "venv/lib/python3.10/site-packages"))

import face_recognition_models
os.environ["FACE_RECOGNITION_MODEL_LOCATION"] = os.path.dirname(face_recognition_models.__file__)

from flask import Flask, request, jsonify
from flask_cors import CORS
import face_recognition
import numpy as np
import base64
import cv2
from datetime import datetime, timedelta

# ---------------- APP ---------------- #
app = Flask(__name__)
CORS(app)

# ---------------- MEDIAPIPE ---------------- #
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True
)

# ---------------- GLOBAL STATE ---------------- #
blink_counter = 0
blink_detected = False
prev_nose_x = None
movement_detected = False
previous_frame = None

# ---------------- DATA ---------------- #
known_encodings = []
known_names = []
marked_students = {}

# ---------------- LOAD FACES ---------------- #
def load_known_faces():
    folder = "Students"

    if not os.path.exists(folder):
        print("❌ Students folder not found!")
        return

    for filename in os.listdir(folder):
        if filename.lower().endswith((".png", ".jpg", ".jpeg")):
            path = os.path.join(folder, filename)

            image = face_recognition.load_image_file(path)
            encodings = face_recognition.face_encodings(image)

            if len(encodings) > 0:
                known_encodings.append(encodings[0])
                known_names.append(os.path.splitext(filename)[0])
                print("✅ Loaded:", filename)

load_known_faces()

# ---------------- BLINK FUNCTION ---------------- #
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

# ---------------- SAVE CSV ---------------- #
def save_to_csv(name, status, time_now):
    file = os.path.abspath("attendance.csv")
    print("Saving to:", file)
    current_time = datetime.now()

    if name in marked_students:
        if current_time - marked_students[name] < timedelta(hours=1):
            print(f"⚠️ {name} already marked within 1 hour")
            return

    file_exists = os.path.exists(file)

    try:
        with open(file, mode='a', newline='') as f:
            writer = csv.writer(f)

            if not file_exists:
                writer.writerow(["Name", "Status", "Time"])

            writer.writerow([name, status, time_now])

        marked_students[name] = current_time
        print("✅ Saved:", name)

    except Exception as e:
        print("CSV Error:", e)

# ---------------- HOME ---------------- #
@app.route("/")
def home():
    return "✅ Server is running"

# ---------------- DETECT ---------------- #
@app.route('/detect', methods=['POST'])
def detect():
    global blink_counter, blink_detected
    global prev_nose_x, movement_detected
    global previous_frame

    try:
        data = request.json['image']

        # Decode
        img_data = base64.b64decode(data.split(',')[1])
        np_arr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb)
        faces = face_recognition.face_encodings(rgb, face_locations)

        time_now = datetime.now().strftime("%H:%M:%S")

        # ❌ No face
        if len(faces) == 0:
            return jsonify({"name": "No Face", "match": False, "status": "No Face"})

        # ❌ Multiple faces
        if len(face_locations) > 1:
            return jsonify({"name": "Multiple Faces", "match": False, "status": "Proxy Detected"})

        # ---------------- DISTANCE CHECK ---------------- #
        top, right, bottom, left = face_locations[0]
        face_area = ((right - left) * (bottom - top)) / (frame.shape[0] * frame.shape[1])

        if face_area > 0.5:
            return jsonify({"name": "Too Close", "match": False, "status": "Move Back"})

        if face_area < 0.02:
            return jsonify({"name": "Too Far", "match": False, "status": "Come Closer"})

        # ---------------- FRAME MOVEMENT ---------------- #
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        if previous_frame is not None:
            diff = cv2.absdiff(previous_frame, gray)
            movement = np.sum(diff)

            if movement > 300000:
                movement_detected = True

        previous_frame = gray

        # ---------------- MEDIAPIPE ---------------- #
        results = face_mesh.process(rgb)

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:

                # 👁️ Blink detection
                left_eye = [
                    (face_landmarks.landmark[33].x, face_landmarks.landmark[33].y),
                    (face_landmarks.landmark[160].x, face_landmarks.landmark[160].y),
                    (face_landmarks.landmark[158].x, face_landmarks.landmark[158].y),
                    (face_landmarks.landmark[133].x, face_landmarks.landmark[133].y),
                    (face_landmarks.landmark[153].x, face_landmarks.landmark[153].y),
                    (face_landmarks.landmark[144].x, face_landmarks.landmark[144].y),
                ]

                ear = eye_aspect_ratio(left_eye)

                if ear < 0.2:
                    blink_counter += 1
                else:
                    if blink_counter > 2:
                        blink_detected = True
                    blink_counter = 0

                # 🎯 Head movement
                nose_x = face_landmarks.landmark[1].x

                if prev_nose_x is not None:
                    if abs(nose_x - prev_nose_x) > 0.015:
                        movement_detected = True

                prev_nose_x = nose_x

        # ---------------- TEXTURE CHECK ---------------- #
        # ---------------- ADVANCED PHONE DETECTION ---------------- #

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # 1️⃣ Texture check
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

            # 2️⃣ Brightness check (phones emit light)
            brightness = np.mean(gray)

            # 3️⃣ Edge density (real faces have more natural variation)
            edges = cv2.Canny(gray, 100, 200)
            edge_density = np.sum(edges) / (frame.shape[0] * frame.shape[1])

            # 🔥 Combined logic
            if (
                laplacian_var < 35   # low texture
                or brightness > 280  # too bright (screen glow)
                or edge_density < 3  # flat surface
            ):
                return jsonify({
                    "name": "Screen",
                    "match": False,
                    "status": "Phone Detected"
    })

        # ---------------- FACE MATCH ---------------- #
        face = faces[0]
        matches = face_recognition.compare_faces(known_encodings, face)
        distances = face_recognition.face_distance(known_encodings, face)

        if len(distances) > 0:
            best_match_index = np.argmin(distances)

            if matches[best_match_index]:

                # 🔥 ONLY require one liveness condition (not both)
                if not (blink_detected or movement_detected):
                    return jsonify({
                        "name": "Liveness Failed",
                        "match": False,
                        "status": "Blink OR Move Head"
                    })

                name = known_names[best_match_index]

                save_to_csv(name, "Present", time_now)

                # 🔥 Reset after success
                blink_detected = False
                movement_detected = False

                return jsonify({
                    "name": name,
                    "match": True,
                    "time": time_now,
                    "status": "Present"
                })

        # ❌ Proxy
        save_to_csv("Proxy", "Proxy", time_now)

        return jsonify({
            "name": "Unknown",
            "match": False,
            "time": time_now,
            "status": "Proxy Detected"
        })

    except Exception as e:
        print("❌ ERROR:", e)
        return jsonify({
            "name": "Error",
            "match": False,
            "status": "Error"
        })

# ---------------- RUN ---------------- #
if __name__ == '__main__':
    app.run(debug=True)