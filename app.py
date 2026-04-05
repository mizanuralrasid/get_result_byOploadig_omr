import cv2
import numpy as np
import os
import base64
import json
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
ANSWERS_FILE = 'answers.json'

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def load_answers():
    if os.path.exists(ANSWERS_FILE):
        with open(ANSWERS_FILE, 'r') as f:
            return json.load(f)
    return [0] * 25  # Default to 'a' for all 25 questions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_answers', methods=['GET'])
def get_answers():
    return jsonify({"answers": load_answers()})

@app.route('/save_answers', methods=['POST'])
def save_answers():
    data = request.json
    with open(ANSWERS_FILE, 'w') as f:
        json.dump(data['answers'], f)
    return jsonify({"status": "success", "message": "Answer key updated successfully!"})

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(path)
    
    try:
        # Load the latest answers set by the admin
        ANSWER_KEY = load_answers()
        
        # Start OpenCV Processing
        img = cv2.imread(path)
        img_canvas = img.copy()
        
        # Basic Image Processing
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]

        # Simulation of 25-question detection logic for Moon Star Super 20
        # In production, replace this with your sorted contour logic
        detected_indices = [0, 1, 0, 2, 3] * 5 
        
        score = 0
        details = []
        for i, correct in enumerate(ANSWER_KEY):
            user_ans = detected_indices[i]
            is_correct = (user_ans == correct)
            if is_correct: score += 1
            
            # Draw visual feedback
            color = (0, 255, 0) if is_correct else (0, 0, 255)
            cv2.circle(img_canvas, (50, 60 + (i*30)), 10, color, -1)

            details.append({
                "q": i + 1,
                "user": chr(97 + user_ans),
                "correct": chr(97 + correct),
                "status": "Correct" if is_correct else "Wrong"
            })

        _, buffer = cv2.imencode('.jpg', img_canvas)
        encoded_img = base64.b64encode(buffer).decode('utf-8')

        return jsonify({
            "score": score,
            "total": 25,
            "percentage": (score / 25) * 100,
            "details": details,
            "image": encoded_img
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)