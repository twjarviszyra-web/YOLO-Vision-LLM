import os
import cv2
import time
import base64
import threading
from dotenv import load_dotenv
from ultralytics import YOLO
from mistralai import Mistral

class CyberVisionSystem:
    def __init__(self):
        """Initialize the Vision System, Models, and State variables."""
        # 1. Load API Key securely
        load_dotenv()
        self.api_key = os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("[ERROR] MISTRAL_API_KEY not found in .env file!")

        self.client = Mistral(api_key=self.api_key)
        
        # 2. Initialize YOLO11 (Nano for speed)
        print("[SYSTEM] Loading YOLO11 Model...")
        self.yolo_model = YOLO('yolo11n.pt') 
        
        # 3. State Management
        self.latest_frame = None
        self.is_thinking = False
        self.running = True
        self.lock = threading.Lock()

    def encode_image(self, frame_bgr):
        """Compresses and converts the image to base64 for fast API upload."""
        small_frame = cv2.resize(frame_bgr, (512, 512))
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), 60] 
        _, buffer = cv2.imencode('.jpg', small_frame, encode_param)
        return f"data:image/jpeg;base64,{base64.b64encode(buffer).decode('utf-8')}"

    def ask_pixtral(self, question: str, frame_bgr):
        """Handles the API call to Mistral's Pixtral model in a separate thread."""
        self.is_thinking = True
        
        print(f"\n[SYSTEM] Transmitting visual data to Pixtral...")
        print(f"[USER] '{question}'\n")
        
        start_time = time.time()
        
        try:
            base64_image = self.encode_image(frame_bgr)
            
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"Answer directly and in under 15 words. {question}"},
                        {"type": "image_url", "image_url": base64_image}
                    ]
                }
            ]
            
            print("[PIXTRAL]: ", end="", flush=True)
            first_token_time = None
            
            # Streaming response for real-time terminal output
            stream_response = self.client.chat.stream(
                model="pixtral-large-2411",
                messages=messages,
                temperature=0.4,
                max_tokens=100
            )
            
            for chunk in stream_response:
                content = chunk.data.choices[0].delta.content
                if content:
                    if first_token_time is None:
                        first_token_time = time.time() - start_time
                    print(content, end="", flush=True)

            total_time = time.time() - start_time
            print(f"\n\n[METRICS] Time to First Word: {first_token_time:.2f}s | Total Time: {total_time:.2f}s")
            print("="*60)
            
        except Exception as e:
            print(f"\n[ERROR] API Failure: {str(e)}")
            
        finally:
            self.is_thinking = False

    def camera_worker(self):
        """Background thread handling OpenCV camera feed and YOLO detection."""
        cap = cv2.VideoCapture(0)
        
        while self.running and cap.isOpened():
            success, frame = cap.read()
            if not success:
                continue
                
            # Thread-safe frame update
            with self.lock:
                self.latest_frame = frame.copy()
            
            height, width, _ = frame.shape
            
            # --- YOLO11 REAL-TIME DETECTION ---
            # Swapped back to standard detection to fix the 'lap' module error
            results = self.yolo_model(frame, verbose=False)
            annotated_frame = results[0].plot()
            
            # --- SLEEK HUD OVERLAY ---
            c = (0, 255, 0) # Terminal Green
            
            # 1. Subtle Corner Brackets
            b_len, t = 30, 2
            cv2.line(annotated_frame, (10, 10), (10+b_len, 10), c, t)
            cv2.line(annotated_frame, (10, 10), (10, 10+b_len), c, t)
            cv2.line(annotated_frame, (width-10, 10), (width-10-b_len, 10), c, t)
            cv2.line(annotated_frame, (width-10, 10), (width-10, 10+b_len), c, t)
            cv2.line(annotated_frame, (10, height-10), (10+b_len, height-10), c, t)
            cv2.line(annotated_frame, (10, height-10), (10, height-10-b_len), c, t)
            cv2.line(annotated_frame, (width-10, height-10), (width-10-b_len, height-10), c, t)
            cv2.line(annotated_frame, (width-10, height-10), (width-10, height-10-b_len), c, t)

            # 2. Minimal Center Reticle
            cx, cy = width//2, height//2
            cv2.circle(annotated_frame, (cx, cy), 2, (0, 0, 255), -1)
            cv2.circle(annotated_frame, (cx, cy), 80, (0, 150, 0), 1, cv2.LINE_AA)
            cv2.line(annotated_frame, (cx-90, cy), (cx-70, cy), c, 1)
            cv2.line(annotated_frame, (cx+70, cy), (cx+90, cy), c, 1)

            # 3. Status Display Box
            cv2.rectangle(annotated_frame, (15, 20), (280, 75), (0, 20, 0), -1)
            cv2.rectangle(annotated_frame, (15, 20), (280, 75), c, 1)
            
            if self.is_thinking:
                cv2.putText(annotated_frame, "TX: ACTIVE (UPLINK)", (25, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 165, 255), 1)
                cv2.putText(annotated_frame, "MODEL: Pixtral-Large", (25, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
            else:
                cv2.putText(annotated_frame, "TX: STANDBY", (25, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 1)
                cv2.putText(annotated_frame, "TRACKER: YOLO11 LIVE", (25, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.4, c, 1)

            # Show the GUI
            cv2.imshow("Cyber-Vision HUD", annotated_frame)
            
            # Local kill switch
            if cv2.waitKey(1) & 0xFF == ord('q'):
                self.running = False
                break

        cap.release()
        cv2.destroyAllWindows()

    def run(self):
        """Main terminal loop handling user input."""
        os.system('cls' if os.name == 'nt' else 'clear')
        
        print("="*60)
        print(" BOOTING CYBER-VISION SYSTEM...")
        print("="*60)
        
        # Start Camera Thread
        cam_thread = threading.Thread(target=self.camera_worker, daemon=True)
        cam_thread.start()
        
        time.sleep(2) # Give camera time to warm up
        
        print("\n[SYSTEM] Vision Online. YOLO11 Detection Active.")
        print("[SYSTEM] Output routed to terminal. Type 'q' to exit.\n")
        
        while self.running:
            try:
                question = input(">>> Enter command or question: ")
                
                if question.lower() in ['q', 'quit', 'exit']:
                    print("[SYSTEM] Initiating shutdown...")
                    self.running = False
                    break
                    
                with self.lock:
                    frame_copy = self.latest_frame.copy() if self.latest_frame is not None else None
                
                if frame_copy is not None:
                    # Spawn thread for LLM so it doesn't block terminal input
                    threading.Thread(target=self.ask_pixtral, args=(question, frame_copy), daemon=True).start()
                else:
                    print("[ERROR] Camera feed not established yet.")
                    
            except KeyboardInterrupt:
                self.running = False
                break
                
        print("[SYSTEM] System Offline.")

if __name__ == "__main__":
    system = CyberVisionSystem()
    system.run()