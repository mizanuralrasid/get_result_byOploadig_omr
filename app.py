import json

# Path to store the answers
ANSWERS_FILE = 'answers.json'

def load_answers():
    if os.path.exists(ANSWERS_FILE):
        with open(ANSWERS_FILE, 'r') as f:
            return json.load(f)
    # Default: 25 'a' answers if file doesn't exist
    return [0] * 25

@app.route('/get_answers', methods=['GET'])
def get_answers():
    return jsonify({"answers": load_answers()})

@app.route('/save_answers', methods=['POST'])
def save_answers():
    data = request.json
    with open(ANSWERS_FILE, 'w') as f:
        json.dump(data['answers'], f)
    return jsonify({"status": "success", "message": "Answer key updated!"})

# Update your existing process_omr function to use load_answers()
def process_omr(image_path):
    ANSWER_KEY = load_answers()
    # ... (rest of your existing OpenCV logic)
