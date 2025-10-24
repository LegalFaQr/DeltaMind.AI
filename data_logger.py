import cv2
import csv
import time
import random
from datetime import datetime

# --- Configuration ---
VIDEO_OUTPUT_FILE = "session_video.avi"
TELEMETRY_OUTPUT_FILE = "session_telemetry.csv"
WEBCAM_INDEX = 0  # 0 is usually the built-in webcam
SIMULATION_INTERVAL_SEC = 0.1  # Log data 10 times per second

# --- Video Setup ---
cap = cv2.VideoCapture(WEBCAM_INDEX)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = 20.0  # We'll force 20fps for the output video
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(VIDEO_OUTPUT_FILE, fourcc, fps, (frame_width, frame_height))

# --- Telemetry Setup ---
csv_file = open(TELEMETRY_OUTPUT_FILE, 'w', newline='')
csv_writer = csv.writer(csv_file)
csv_writer.writerow(['timestamp', 'speed', 'brake', 'throttle'])

print(f"Starting data logger. Press 'q' to stop.")
print(f"Logging video to: {VIDEO_OUTPUT_FILE}")
print(f"Logging telemetry to: {TELEMETRY_OUTPUT_FILE}")

# --- Simulation Variables ---
current_speed = 60
current_throttle = 0.5
current_brake = 0.0
last_log_time = time.time()

try:
    while True:
        # --- Video Capture ---
        ret, frame = cap.read()
        if not ret:
            print("Error: Can't receive frame. Exiting ...")
            break
        
        # Write the frame to the video file
        out.write(frame)
        
        # Display the resulting frame
        cv2.imshow('DriveCoach Logger (Press "q" to quit)', frame)

        # --- Telemetry Simulation & Logging ---
        current_time = time.time()
        
        # We only log telemetry at the specified interval
        if current_time - last_log_time >= SIMULATION_INTERVAL_SEC:
            # Get a UTC timestamp in high precision
            utc_timestamp = datetime.utcnow().timestamp()

            # Simulate some simple "driving"
            if random.random() < 0.1:  # 10% chance to brake
                current_brake = round(random.uniform(0.5, 1.0), 2)
                current_throttle = 0.0
            else:
                current_brake = 0.0
                current_throttle = round(random.uniform(0.2, 0.8), 2)
            
            # Adjust speed based on throttle/brake
            if current_brake > 0:
                current_speed -= 5 * current_brake
            else:
                current_speed += 3 * current_throttle
            
            current_speed = max(0, min(200, current_speed)) # Clamp speed

            # Write to CSV
            csv_writer.writerow([
                utc_timestamp, 
                round(current_speed, 2), 
                current_brake, 
                current_throttle
            ])
            
            last_log_time = current_time

        # --- Quit Condition ---
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Stopping logger...")
            break

except KeyboardInterrupt:
    print("Logger interrupted.")

finally:
    # Release everything
    cap.release()
    out.release()
    csv_file.close()
    cv2.destroyAllWindows()
    print("Logging complete.")