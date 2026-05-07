import cv2
import mediapipe as mp
import time
import os

# Force display to HDMI (Remove if not using a physical monitor)
os.environ["DISPLAY"] = ":0"

class FaceTracker:
    def __init__(self, index=0):
        # 1. Initialize MediaPipe
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0, 
            min_detection_confidence=0.5
        )
        
        # 2. Setup Camera
        self.cap = cv2.VideoCapture(index)
        self.target_w = 320
        self.target_h = 240
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.target_w)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.target_h)
        
        # Determine center origin
        self.center_x = self.target_w // 2
        self.center_y = self.target_h // 2

    def get_face_coords(self):
        """Returns (rel_x, rel_y) or (None, None) if no face detected."""
        start_time = time.perf_counter() # High precision timer
        
        success, frame = self.cap.read()
        if not success:
            return None, None

        # Fix orientation (Upside down camera)
        frame = cv2.flip(frame, 0)

        # Convert and Process
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(frame_rgb)

        rel_x, rel_y = None, None

        if results.detections:
            # Take the most prominent face
            detection = results.detections[0]
            bboxC = detection.location_data.relative_bounding_box
            
            # Convert to pixel coordinates
            face_x = int((bboxC.xmin + bboxC.width / 2) * self.target_w)
            face_y = int((bboxC.ymin + bboxC.height / 2) * self.target_h)

            # Map to Center-Origin (Cartesian)
            rel_x = face_x - self.center_x
            rel_y = self.center_y - face_y

        # Calculate Latency
        end_time = time.perf_counter()
        processing_time = (end_time - start_time) * 1000 # Convert to milliseconds

        # Terminal output as requested
        if rel_x is not None:
            print(f"X: {rel_x:4} | Y: {rel_y:4} | Latency: {processing_time:.2f}ms")
        else:
            print(f"No Face Detected  | Latency: {processing_time:.2f}ms")

        # Optional: Show the feed (Comment out to save CPU)
        #cv2.imshow('Robot Vision', frame)
        #cv2.waitKey(1)

        return rel_x, rel_y

    def close(self):
        self.cap.release()
        cv2.destroyAllWindows()

# --- Example of how to use this in your main loop ---
if __name__ == "__main__":
    tracker = FaceTracker(index=0)
    
    try:
        while True:
            coords = tracker.get_face_coords()
            # Now you can use coords[0] and coords[1] for your motors!
            
    except KeyboardInterrupt:
        tracker.close()
        print("\nVision system stopped.")