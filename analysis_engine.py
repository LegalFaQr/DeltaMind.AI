import cv2
import pandas as pd
import json
import time
import random
import numpy as np

# --- Configuration ---
VIDEO_INPUT_FILE = "session_video.avi"
TELEMETRY_INPUT_FILE = "session_telemetry.csv"
FACE_MODEL_FILE = 'haarcascade_frontalface_default.xml'

COGNITIVE_OUTPUT_FILE = "cognitive_data.csv"
FUSED_OUTPUT_FILE = "fused_session_data.csv"
REPORT_OUTPUT_FILE = "analysis_report.json"

# --- Main Analysis Functions ---

def analyze_video_cognitive(video_path, telemetry_df):
    """
    Reads the video file, performs face detection, and *simulates*
    cognitive data (stress, fatigue) based on whether a face is found.
    
    This is the part you would replace with a real emotion AI model.
    """
    print(f"Starting video analysis for '{video_path}'...")
    
    try:
        face_cascade = cv2.CascadeClassifier(FACE_MODEL_FILE)
    except Exception as e:
        print(f"Error loading face model: {e}")
        print(f"Please make sure '{FACE_MODEL_FILE}' is in the same directory.")
        return
        
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    video_duration_sec = total_frames / fps
    
    # Get the start and end times from the telemetry data
    session_start_time = telemetry_df['timestamp'].min()
    session_end_time = telemetry_df['timestamp'].max()
    
    cognitive_data = []
    
    # --- Simulation Variables ---
    current_fatigue = 0.1
    stress_level = 0.2
    
    frame_count = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_count += 1
        
        # Calculate the real-world timestamp for this frame
        current_video_time_sec = frame_count / fps
        current_timestamp = session_start_time + current_video_time_sec
        
        if current_timestamp > session_end_time:
            break
            
        # --- This is the "Mock" AI Core ---
        # 1. Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 2. Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) > 0:
            # Face was found! Simulate lower stress, but increasing fatigue.
            stress_level = max(0.1, stress_level - 0.05)
            # Simulate a "stress spike" if the driver is braking hard
            # We look up the *nearest* telemetry data for this frame's timestamp
            nearest_telemetry = telemetry_df.iloc[telemetry_df['timestamp'].sub(current_timestamp).abs().idxmin()]
            if nearest_telemetry['brake'] > 0.8:
                stress_level = random.uniform(0.7, 0.9)
            
        else:
            # No face found (driver looking away?) -> Simulate a stress spike
            stress_level = min(1.0, stress_level + 0.1)

        # 3. Simulate fatigue increasing over time
        current_fatigue += 0.0001 # Slow increase per frame
        
        cognitive_data.append({
            "timestamp": current_timestamp,
            "stress": round(stress_level, 3),
            "fatigue": round(current_fatigue, 3)
        })
        
        if frame_count % 100 == 0:
            print(f"  ... analyzed frame {frame_count}/{total_frames}")

    cap.release()
    
    # Save the cognitive data
    cognitive_df = pd.DataFrame(cognitive_data)
    cognitive_df.to_csv(COGNITIVE_OUTPUT_FILE, index=False)
    print("Video analysis complete. Cognitive data saved.")
    return cognitive_df

def fuse_data(telemetry_file, cognitive_file):
    """
    Merges telemetry and cognitive data using the timestamp.
    """
    print("Fusing data streams...")
    telemetry_df = pd.read_csv(telemetry_file)
    cognitive_df = pd.read_csv(cognitive_file)
    
    # This is the core "magic"
    # It merges the two dataframes, matching the nearest timestamp
    # This aligns the high-frequency telemetry with the lower-frequency cognitive data
    fused_df = pd.merge_asof(
        telemetry_df.sort_values('timestamp'),
        cognitive_df.sort_values('timestamp'),
        on='timestamp',
        direction='nearest' # You can also use 'backward' or 'forward'
    )
    
    fused_df.to_csv(FUSED_OUTPUT_FILE, index=False)
    print("Data fusion complete.")
    return fused_df

def find_insights(fused_df):
    """
    Runs simple rules-based analysis to find "insights".
    """
    print("Generating insights...")
    insights = []
    
    # Insight 1: High Stress + Hard Braking
    high_stress_braking = fused_df[
        (fused_df['stress'] > 0.8) & 
        (fused_df['brake'] > 0.9)
    ]
    if not high_stress_braking.empty:
        event_time = high_stress_braking.iloc[0]['timestamp']
        insights.append(f"INSIGHT: A high-stress event (level {high_stress_braking.iloc[0]['stress']:.2f}) was detected during a hard-braking maneuver at timestamp {event_time:.0f}.")

    # Insight 2: High Fatigue
    avg_fatigue = fused_df['fatigue'].mean()
    if avg_fatigue > 0.4:
        insights.append(f"INSIGHT: Average fatigue for the session was high ({avg_fatigue:.2f}). This can reduce reaction time.")

    # Insight 3: Erratic Throttle during High Stress
    high_stress_throttle = fused_df[
        (fused_df['stress'] > 0.7) &
        (fused_df['throttle'].diff().abs() > 0.5) # 'diff' finds change between rows
    ]
    if not high_stress_throttle.empty:
        insights.append("INSIGHT: Erratic throttle control was detected during high-stress periods. This can lead to instability.")

    if not insights:
        insights.append("A clean session! No major cognitive/performance correlations found.")
        
    # Save report
    with open(REPORT_OUTPUT_FILE, 'w') as f:
        json.dump({"insights": insights}, f)
        
    print("Insights generated.")
    return insights

# --- Main Execution ---
if __name__ == "__main__":
    start_time = time.time()
    
    print("--- Starting DriveCoach Analysis Engine ---")
    
    # 1. Load telemetry to get time range
    try:
        telemetry_df = pd.read_csv(TELEMETRY_INPUT_FILE)
    except FileNotFoundError:
        print(f"Error: '{TELEMETRY_INPUT_FILE}' not found.")
        print("Please run 'python data_logger.py' first.")
        exit()

    # 2. Analyze video to get cognitive data
    analyze_video_cognitive(VIDEO_INPUT_FILE, telemetry_df)
    
    # 3. Fuse data
    fused_data = fuse_data(TELEMETRY_INPUT_FILE, COGNITIVE_OUTPUT_FILE)
    
    # 4. Find insights
    find_insights(fused_data)
    
    end_time = time.time()
    print("--- Analysis Complete ---")
    print(f"Total time: {end_time - start_time:.2f} seconds")
    print(f"\nNext step: Run 'streamlit run dashboard.py' to see your results.")