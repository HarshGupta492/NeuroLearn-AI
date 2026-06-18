# NeuroLearn-AI: Advanced Focus & RAG System (ansh-rag-support)

This branch implements a GPU-accelerated Computer Vision system and an ephemeral RAG engine designed to maximize study efficiency through real-time behavioral monitoring and intelligent comprehension checks.

## Core Features

### 1. Ephemeral RAG Engagement Engine
*   **Description:** Uses Google AI Studio (Gemini) to index study materials (PDFs, transcripts) in-memory for the duration of a session.
*   **Smart Intercept:** If the CV system detects gaze-away for > 60 seconds, the system pauses and issues a "Comprehension Challenge" generated from the material seen so far.
*   **Privacy First:** All "knowledge bases" are destroyed immediately upon session disconnect.
*   **Advantage:** Enforces active learning and ensures the student isn't just idling while the material plays.

### 2. Device-Aware Gaze Border Tracking
*   **Description:** Maps the gaze trajectory against estimated screen boundaries using MediaPipe Iris.
*   **Advantage:** Prevents "faked" focus; ensures the user's eyes are actually within the interactive area.

### 3. Dynamic Posture Correction
*   **Description:** Monitors eye-level vs screen center to combat fatigue and "Computer Neck."
*   **Advantage:** Maintains an alert physiological state for better retention.

### 4. GPU-Accelerated Phone Detection
*   **Description:** Real-time YOLOv8 inference to detect mobile devices.
*   **Advantage:** Immediate focus penalty if a phone is used.

## Advanced Analytical Reporting

### 5. AI-Enhanced Session Reports
*   **Description:** Generates reports that correlate physiological focus data with the specific study content using the RAG engine.
*   **Metrics Included:** Focus trends, slouching frequency, and AI-generated insights on topic-specific engagement.
*   **Advantage:** Provides data-driven insights into which topics cause the most distraction.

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
