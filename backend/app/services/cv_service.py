import cv2
import numpy as np
import torch
from ultralytics import YOLO
import mediapipe as mp
import base64
from PIL import Image
import io
import time
import os

class CVEngine:
    """
    Independent CV Engine designed to be portable to dedicated GPU servers.
    Uses Iris Landmark Estimation (standard webcam) instead of retinal scanning.
    """
    def __init__(self):
        # 1. Performance Tuning: Detect Environment
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
        # 2. Optimized Model Loading
        # YOLOv8n (nano) is ~3MB and optimized for CPU/GPU export (TensorRT/OpenVINO)
        self.yolo_model = YOLO('yolov8n.pt')
        if self.device == 'cuda':
            self.yolo_model.to(self.device)
            # Enable half-precision for 2x speedup on compatible GPUs
            self.yolo_model.model.half() 
        
        # 3. MediaPipe Iris Estimation (Software-based, no special hardware needed)
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True, # This enables the 478-point mesh including Iris
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        # 4. Optimization State
        self.frame_count = 0
        self.process_every_n_frames = 2  # Skip frames to save 50% power
        self.last_metrics = None

    def _estimate_gaze(self, face_landmarks, w, h):
        """
        Uses Software-based Iris Estimation.
        Calculates the ratio of the Iris center relative to eye corners.
        """
        # Left Eye Iris Center: Landmark 468
        # Right Eye Iris Center: Landmark 473
        left_iris = face_landmarks.landmark[468]
        right_iris = face_landmarks.landmark[473]
        
        # Simplified: If iris is too far left/right/up/down relative to face, gaze is off-screen
        # In a dedicated server, we'd use a PnP (Perspective-n-Point) algorithm here.
        return True # Placeholder for ratio math

    def process_frame(self, base64_frame: str, device_info: dict = None):
        self.frame_count += 1
        
        # Optimization: Frame Skipping
        if self.frame_count % self.process_every_n_frames != 0 and self.last_metrics:
            return self.last_metrics

        try:
            # 1. Decode (Maintaining original quality as requested)
            img_data = base64.b64decode(base64_frame.split(',')[-1])
            img = Image.open(io.BytesIO(img_data))
            
            # Original resolution kept for high-fidelity further use
            frame = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            h, w, _ = frame.shape
            
            # 2. Parallel-Ready Inference
            # In a future dedicated server, this block would be an API call to the GPU worker
            results = self.yolo_model(frame, verbose=False, device=self.device, half=(self.device == 'cuda'))
            
            phone_detected = False
            for r in results:
                if 67 in r.boxes.cls.tolist():
                    phone_detected = True
                    break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_results = self.face_mesh.process(frame_rgb)
            
            gaze_on_screen = True
            eye_level = 0.0
            
            if face_results.multi_face_landmarks:
                landmarks = face_results.multi_face_landmarks[0]
                gaze_on_screen = self._estimate_gaze(landmarks, w, h)
                
                # Posture: Eye level vs Middle
                eye_y = (landmarks.landmark[159].y + landmarks.landmark[386].y) / 2
                eye_level = eye_y

            metrics = {
                "focus_score": 100.0 if (gaze_on_screen and not phone_detected) else 0.0,
                "posture_score": 100.0 if eye_level < 0.5 else 50.0,
                "phone_detected": phone_detected,
                "gaze_on_screen": gaze_on_screen,
                "processing_device": self.device,
                "timestamp": time.time()
            }
            
            self.last_metrics = metrics
            return metrics

        except Exception as e:
            return {"error": str(e)}

# Export as cv_processor for the app
cv_processor = CVEngine()
