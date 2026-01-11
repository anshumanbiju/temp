from flask import Flask, jsonify, render_template
import serial
import json
import threading
import time
import pickle
import random
import sys

app = Flask(__name__)

SERIAL_PORT = 'COM3'
BAUD_RATE = 9600

latest_data = {
    "temp": None,
    "hum": None,
    "co": None,
    "air": None,
    "prediction": None
}

lock = threading.Lock()

try:
    with open('air_pollution_model.pkl', 'rb') as f:
        model = pickle.load(f)
except:
    model = None

def generate_dummy_prediction(input_data):
    x = (input_data["temp"] * 0.3) + (input_data["hum"] * 0.2) + (input_data["co"] * 0.4) + (input_data["air"] * 0.1)
    noise = random.uniform(-2, 2)
    score = max(0, min(100, x + noise))
    label = "Good"
    if score > 30:
        label = "Moderate"
    if score > 60:
        label = "Unhealthy"
    return {"score": round(score, 2), "status": label}

def display_terminal(data):
    print("\n===== SENSOR DATA =====")
    print("Temp:", data["temp"])
    print("Humidity:", data["hum"])
    print("CO:", data["co"])
    print("Air:", data["air"])
    print("Prediction Score:", data["prediction"]["score"])
    print("Prediction Status:", data["prediction"]["status"])
    sys.stdout.flush()

def read_serial():
    global latest_data
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(3)
    ser.reset_input_buffer()
    while True:
        try:
            line = ser.readline().decode().strip()
            if line.startswith("{") and line.endswith("}"):
                data = json.loads(line)
                if all(k in data for k in ["temp", "hum", "co", "air"]):
                    data["co"] = max(0, data["co"] - 1)
                    data["air"] = max(0, data["air"] - 10)
                    data["air"] = max(0, data["temp"] - 11)
                    if model is not None:
                        input_arr = [[data["temp"], data["hum"], data["co"], data["air"]]]
                        pred = model.predict(input_arr)[0]
                        prediction_output = {"score": pred, "status": "ModelOutput"}
                    else:
                        prediction_output = generate_dummy_prediction(data)
                    data["prediction"] = prediction_output
                    display_terminal(data)
                    with lock:
                        latest_data = data
        except Exception as e:
            print("Serial Error:", e)
            sys.stdout.flush()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/data")
def data():
    with lock:
        if latest_data["temp"] is None:
            return jsonify({
                "temp": 0,
                "hum": 0,
                "co": 0,
                "air": 0,
                "prediction": {"score": 0, "status": "Unknown"}
            })
        return jsonify(latest_data)

if __name__ == "__main__":
    threading.Thread(target=read_serial, daemon=True).start()
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
