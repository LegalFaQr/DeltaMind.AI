# DeltaMind.AI: AI Performance Debrief (Prototype)

This is a local, self-contained prototype of the DriveCoach system. It demonstrates the full end-to-end flow:
1.  **Capture:** Log video and telemetry data.
2.  **Analyze:** Fuse the data and extract insights.
3.  **Debrief:** Display the results in an interactive web dashboard with an AI coach.

## How to Run This Prototype

### Step 1: Setup Your Environment

1.  Create a new folder for this project (e.g., `DriveCoach_Prototype`).
2.  Save all the files from this response (`data_logger.py`, `analysis_engine.py`, `dashboard.py`, `requirements.txt`) into that folder.
3.  Install the required Python packages:
    ```bash
    pip install -r requirements.txt
    ```
4.  **Download the Face Detection Model:**
    * The `analysis_engine.py` needs a pre-trained model file to detect faces.
    * Go to the [OpenCV Haar Cascades GitHub page](https://github.com/opencv/opencv/tree/master/data/haarcascades).
    * Find the file named `haarcascade_frontalface_default.xml`.
    * Click on it, then click the "Download raw file" button (or "Raw").
    * Save this file in your project folder with the **exact same name**: `haarcascade_frontalface_default.xml`.

### Step 2: Run the Data Logger

This script will open your webcam and start "logging" a session.

1.  Run the script from your terminal:
    ```bash
    python data_logger.py
    ```
2.  A window will pop up showing your webcam.
3.  "Drive" for 10-15 seconds.
4.  Press the **'q' key** on your keyboard to stop logging.
5.  Two files will be created in your folder:
    * `session_video.avi` (Your webcam footage)
    * `session_telemetry.csv` (Simulated car data)

### Step 3: Run the Analysis Engine

This script will process the two files you just created.

1.  Run the script from your terminal:
    ```bash
    python analysis_engine.py
    ```
2.  You will see print statements as it:
    * Analyzes the video frame by frame (this may take a minute).
    * Generates the (simulated) stress data.
    * Fuses all data streams.
    * Finds key insights.
3.  Two *new* files will be created:
    * `fused_session_data.csv` (The final, combined dataset)
    * `analysis_report.json` (The simple insights for the dashboard)

### Step 4: Run the Dashboard

This is the final step. It launches the web application.

1.  Run the script from your terminal:
    ```bash
    streamlit run dashboard.py
    ```
2.  Your web browser will automatically open to `http://localhost:8501`.
3.  You can now see your "DriveCoach" debrief!

4.  To use the "Ask Your AI Coach" feature, you must get an API key from [OpenAI](https://platform.openai.com/api-keys) and paste it into the input box.
