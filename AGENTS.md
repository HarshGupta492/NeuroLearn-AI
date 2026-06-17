# NeuroLearn-AI: Advanced Focus System (ansh-cv-support)

This branch implements a GPU-accelerated, device-aware Computer Vision system designed to maximize study efficiency through real-time physiological and behavioral monitoring.

## Core CV Features

### 1. Device-Aware Gaze Border Tracking
*   **Description:** Automatically detects the host device (PC, Tablet, Mobile) and maps the gaze trajectory against estimated screen boundaries.
*   **Advantage:** Prevents "faked" focus where a user looks just slightly off-camera. It ensures the user's eyes are actually within the interactive area of the learning material.

### 2. Notification "Rabbit Hole" Prevention
*   **Description:** Monitors gaze duration on areas where system notifications typically appear. If the gaze lingers on a notification zone beyond a threshold (2 seconds), a disruptive visual warning is triggered.
*   **Advantage:** Breaks the "micro-distraction" cycle. Instead of a 5-minute scroll starting with one notification, the system redirects the user immediately.

### 3. Dynamic Posture Correction (Eye-Level Threshold)
*   **Description:** Uses MediaPipe Pose and FaceMesh to ensure the user's eye level remains above the vertical center of the screen as captured by the camera.
*   **Advantage:** Directly combats "Computer Neck" and fatigue. Maintains an alert, upright physiological state which is scientifically linked to better retention.

### 4. GPU-Accelerated Object (Phone) Detection
*   **Description:** Real-time YOLOv8 inference to detect mobile devices in the frame.
*   **Advantage:** Immediate focus penalty and session flagging if a phone is used, removing the primary source of digital distraction.

## Advanced Analytical Reporting

### 5. Automated Session Reports (1.5hr+ Threshold)
*   **Description:** Automatically generates a comprehensive behavioral report for any study session exceeding 1.5 hours.
*   **Metrics Included:**
    *   **Iris Location Trends:** Aggregated screen retention data.
    *   **Slouching Frequency:** Percentage of session time spent with poor posture.
    *   **Distraction Level:** Summary of phone detection and off-screen gaze events.
*   **Advantage:** Provides long-term insights into focus stamina and physiological habits, allowing for data-driven study improvements.

### 6. High-Fidelity Capture
*   **Description:** Processes video frames at full resolution to maintain maximum detail for iris landmarking and further research.
*   **Advantage:** Ensures the highest accuracy for behavioral monitoring without sacrificing data quality for future AI model training.

## Architecture

| Component | Technology | Role |
| :--- | :--- | :--- |
| **CV Engine** | Python, CUDA, YOLOv8, MediaPipe | High-fidelity inference and landmark extraction. |
| **Real-time Pipeline** | Fastapi WebSockets | Zero-latency feedback loop (<100ms). |
| **Report Generator** | Python, SQLAlchemy | Post-session analysis for sessions > 1.5 hours. |
| **Device Manager** | Client-side Metadata + CV | Adjusts coordinate mapping based on screen aspect ratios. |
| **Subsystems** | Phone-Specific Tracker (WIP) | Placeholder for dedicated mobile-integrated eye tracking. |
