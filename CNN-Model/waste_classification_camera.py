import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import load_model
import matplotlib.pyplot as plt
from datetime import datetime
import os
import json

class DetectionDataManager:
    def __init__(self, data_file="detection_data.json", auto_clear=True):
        """
        Initialize detection data manager
        
        Args:
            data_file (str): Path to the JSON file for storing detection data
            auto_clear (bool): If True, automatically clear existing data on startup
        """
        self.data_file = data_file
        self.detected_categories = set()  # Use set to store unique categories
        self.detection_history = []  # Store detailed detection history
        
        if auto_clear:
            self.clear_data_file()
            print(f"🗑️  Cleared previous detection data - Starting fresh session")
        else:
            self.load_existing_data()
    
    def clear_data_file(self):
        """Clear the detection data file and reset internal data"""
        try:
            if os.path.exists(self.data_file):
                os.remove(self.data_file)
                print(f"📁 Removed existing data file: {self.data_file}")
        except Exception as e:
            print(f"Error clearing data file: {e}")
        
        # Reset internal data structures
        self.detected_categories = set()
        self.detection_history = []
    
    def load_existing_data(self):
        """Load existing detection data from file if it exists"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.detected_categories = set(data.get('unique_categories', []))
                    self.detection_history = data.get('detection_history', [])
                    print(f"Loaded existing detection data: {len(self.detected_categories)} unique categories")
        except Exception as e:
            print(f"Error loading detection data: {e}")
            self.detected_categories = set()
            self.detection_history = []
    
    def add_detection(self, category, confidence):
        """
        Add a new detection to the data
        
        Args:
            category (str): Detected waste category
            confidence (float): Detection confidence
        """
        # Only add if confidence is above threshold
        if confidence > 0.3:
            # Check if this is a new category
            is_new_category = category not in self.detected_categories
            
            # Add to unique categories set
            self.detected_categories.add(category)
            
            # Add to detailed history
            detection_entry = {
                "category": category,
                "confidence": round(confidence * 100, 2),  # Convert to percentage
                "timestamp": datetime.now().isoformat(),
                "is_new_category": is_new_category
            }
            self.detection_history.append(detection_entry)
            
            # Print info for new categories
            if is_new_category:
                print(f"🆕 NEW CATEGORY DETECTED: {category} ({confidence:.2%})")
            
            # Save data after each detection
            self.save_data()
            
            return is_new_category
        return False
    
    def save_data(self):
        """Save detection data to JSON file"""
        try:
            data = {
                "unique_categories": list(self.detected_categories),
                "total_unique_categories": len(self.detected_categories),
                "detection_history": self.detection_history,
                "last_updated": datetime.now().isoformat(),
                "total_detections": len(self.detection_history)
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(data, f, indent=2)
                
        except Exception as e:
            print(f"Error saving detection data: {e}")
    
    def get_summary(self):
        """Get a summary of detected categories"""
        return {
            "unique_categories": list(self.detected_categories),
            "total_unique": len(self.detected_categories),
            "total_detections": len(self.detection_history)
        }
    
    def print_summary(self):
        """Print a summary of detected categories"""
        print(f"\n📊 DETECTION SUMMARY:")
        print(f"   Unique Categories Found: {len(self.detected_categories)}")
        print(f"   Total Detections: {len(self.detection_history)}")
        print(f"   Categories: {', '.join(sorted(self.detected_categories))}")
        print(f"   Data saved to: {self.data_file}")


class WasteClassifier:
    def __init__(self, model_path):
        """
        Initialize the waste classifier with a trained model
        
        Args:
            model_path (str): Path to the trained model file (.h5)
        """
        self.model_path = model_path
        self.model = None
        self.class_display_names = []  # Will be set after loading model
        self.img_size = (160, 160)  # Size used in training (160x160)
        self.load_model()

    def load_model(self):
        """
        Load the trained model from the specified path
        
        Returns:
            bool: True if model loaded successfully, False otherwise
        """
        try:
            self.model = load_model(self.model_path)
            print(f"Model loaded successfully from {self.model_path}")
            print(f"Model input shape: {self.model.input_shape}")

            # Infer number of classes from model output
            num_classes = self.model.output_shape[-1]
            print(f"Model has {num_classes} output classes")

            # Define the plastic polymer class names
            full_class_display_names = ['HDPE', 'LDPE', 'PC', 'PE', 'PET', 'PP', 'PS',"metal","paper"]
            
            if num_classes > len(full_class_display_names):
                print(f"⚠️ Model has {num_classes} output classes, but only {len(full_class_display_names)} names defined.")
                # Create generic class names if the model has more classes than defined
                self.class_display_names = full_class_display_names + [f"Class {i}" for i in range(len(full_class_display_names), num_classes)]
            elif num_classes < len(full_class_display_names):
                # Only use as many class names as the model has outputs
                print(f"⚠️ Using only the first {num_classes} class names.")
                self.class_display_names = full_class_display_names[:num_classes]
            else:
                self.class_display_names = full_class_display_names
            
            print(f"Class names: {self.class_display_names}")
            return True
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return False

    def preprocess_image(self, image):
        """
        Preprocess an image for prediction
        
        Args:
            image (numpy.ndarray): Input image in BGR format (from OpenCV)
            
        Returns:
            numpy.ndarray: Preprocessed image ready for model prediction
        """
        # Resize to match the model's expected input size
        image_resized = cv2.resize(image, self.img_size)
        
        # Convert BGR to RGB (TensorFlow/Keras models expect RGB)
        image_rgb = cv2.cvtColor(image_resized, cv2.COLOR_BGR2RGB)
        
        # Normalize pixel values to [0, 1]
        image_normalized = image_rgb.astype(np.float32) / 255.0
        
        # Add batch dimension
        return np.expand_dims(image_normalized, axis=0)

    def predict(self, image):
        """
        Predict the class of a waste image
        
        Args:
            image (numpy.ndarray): Input image in BGR format (from OpenCV)
            
        Returns:
            tuple: (predicted_class, confidence)
        """
        if self.model is None:
            return None, 0.0

        processed_image = self.preprocess_image(image)
        predictions = self.model.predict(processed_image, verbose=0)

        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_idx])

        if predicted_class_idx >= len(self.class_display_names):
            print(f"⚠️ Invalid prediction index: {predicted_class_idx}")
            return f"Class {predicted_class_idx}", confidence

        predicted_class = self.class_display_names[predicted_class_idx]
        return predicted_class, confidence

    def get_all_predictions(self, image):
        """
        Get prediction probabilities for all classes
        
        Args:
            image (numpy.ndarray): Input image in BGR format (from OpenCV)
            
        Returns:
            dict: Dictionary mapping class names to probabilities
        """
        if self.model is None:
            return None

        processed_image = self.preprocess_image(image)
        predictions = self.model.predict(processed_image, verbose=0)

        results = {}
        for i, prob in enumerate(predictions[0]):
            class_name = self.class_display_names[i] if i < len(self.class_display_names) else f"Class {i}"
            results[class_name] = float(prob)
        return results


def extract_roi_and_blur_background(image, box_x, box_y, box_width, box_height):
    """
    Extract ROI and blur the background for better focus
    
    Args:
        image: Input image
        box_x, box_y, box_width, box_height: Detection area coordinates
        
    Returns:
        tuple: (roi_image, blurred_display_image)
    """
    # Extract ROI (Region of Interest)
    roi = image[box_y:box_y + box_height, box_x:box_x + box_width]
    
    # Create blurred background
    blurred_image = cv2.GaussianBlur(image, (21, 21), 0)
    
    # Create display image with blurred background
    display_image = blurred_image.copy()
    
    # Place original ROI back on blurred background
    display_image[box_y:box_y + box_height, box_x:box_x + box_width] = roi
    
    return roi, display_image


def draw_predictions(image, predicted_class, confidence, all_predictions=None):
    """
    Draw prediction results on the image with background blur
    
    Args:
        image (numpy.ndarray): Input image in BGR format
        predicted_class (str): Predicted class name
        confidence (float): Prediction confidence
        all_predictions (dict): Dictionary of all class probabilities
        
    Returns:
        numpy.ndarray: Image with predictions drawn and background blurred
    """
    height, width = image.shape[:2]

    # Define detection box
    box_width, box_height = 300, 300
    box_x = (width - box_width) // 2
    box_y = (height - box_height) // 2
    
    # Extract ROI and create blurred background
    roi, display_image = extract_roi_and_blur_background(image, box_x, box_y, box_width, box_height)
    
    # Draw detection box
    cv2.rectangle(display_image, (box_x, box_y), (box_x + box_width, box_y + box_height), (0, 255, 0), 3)
    cv2.putText(display_image, "Detection Area", (box_x, box_y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    # Text styling
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1.0
    thickness = 2

    # Color mapping for different plastic types
    colors = {
        'HDPE': (0, 255, 0),    # Green
        'LDPE': (0, 255, 255),  # Yellow
        'PC': (255, 0, 0),      # Blue
        'PE': (255, 255, 0),    # Cyan
        'PET': (0, 165, 255),   # Orange
        'PP': (128, 0, 128),    # Purple
        'PS': (0, 0, 255),      # Red
        'metal': (255, 0, 255), # Magenta
        'paper': (0, 0, 0), # White
        'No Prediction': (128, 128, 128),  # Gray
    }

    color = colors.get(predicted_class, (255, 255, 255))  # Default to white if class not in colors

    # Draw main prediction with background
    if predicted_class and predicted_class != "No Prediction":
        text = f"{predicted_class}: {confidence:.1%}"
    else:
        text = "Analyzing..."
    
    text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
    text_x = (width - text_size[0]) // 2
    text_y = 50
    cv2.rectangle(display_image, (text_x - 10, text_y - 35), (text_x + text_size[0] + 10, text_y + 10), color, -1)
    cv2.putText(display_image, text, (text_x, text_y), font, font_scale, (255, 255, 255), thickness)

    # Draw confidence bar (only if we have a real prediction)
    if predicted_class and predicted_class != "No Prediction" and confidence > 0:
        bar_width, bar_height = 200, 20
        bar_x = (width - bar_width) // 2
        bar_y = text_y + 30
        cv2.rectangle(display_image, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)
        cv2.rectangle(display_image, (bar_x, bar_y), (bar_x + int(bar_width * confidence), bar_y + bar_height), color, -1)

    # Only show top prediction if confidence is high enough
    if predicted_class and predicted_class != "No Prediction" and confidence > 0.3:  # 30% threshold
        y_offset = 120
        cv2.putText(display_image, "Detected:", (20, y_offset), font, 0.7, (255, 255, 255), 2)
        y_offset += 40
        pred_color = colors.get(predicted_class, (255, 255, 255))
        text = f"{predicted_class}"
        cv2.putText(display_image, text, (20, y_offset), font, 0.8, pred_color, 2)
        y_offset += 35
        cv2.putText(display_image, f"Confidence: {confidence:.1%}", (20, y_offset), font, 0.6, (255, 255, 255), 2)
    elif confidence <= 0.3:
        y_offset = 120
        cv2.putText(display_image, "Place object clearly", (20, y_offset), font, 0.6, (255, 255, 0), 2)
        y_offset += 30
        cv2.putText(display_image, "in detection area", (20, y_offset), font, 0.6, (255, 255, 0), 2)

    # Add instructions
    cv2.putText(display_image, "AUTO DETECTION ON", (20, height - 60), font, 0.6, (0, 255, 0), 2)
    cv2.putText(display_image, "Press 's' to save image", (20, height - 30), font, 0.5, (255, 255, 255), 1)
    cv2.putText(display_image, "Press 'q' to quit", (20, height - 10), font, 0.5, (255, 255, 255), 1)

    return display_image


def save_prediction(image, predicted_class, confidence):
    """
    Save the current frame with prediction result
    
    Args:
        image (numpy.ndarray): Image to save
        predicted_class (str): Predicted class name
        confidence (float): Prediction confidence
    """
    results_dir = "classification_results"
    os.makedirs(results_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{results_dir}/{predicted_class}_{confidence:.2f}_{timestamp}.jpg"
    cv2.imwrite(filename, image)
    print(f"Image saved as: {filename}")


def main():
    # Try different model paths in order of preference
    possible_model_paths = [
        "waste_classification_transfer_learning(90%).h5"
        # "best_plastic_polymer_model.h5",  # From your notebook training
        # "Plastic-Polymer-Classification-CNN-Model.h5",  # Alternative name
        # "model_checkpoint(18 epoch no metal, paper) .h5",  # Checkpoint file
        # "Waste-Classification-CNN-Model.h5"  # Current default
    ]
    
    model_path = None
    for path in possible_model_paths:
        if os.path.exists(path):
            model_path = path
            print(f"Found model file: {path}")
            break
    
    if model_path is None:
        print("No model file found. Please ensure you have a trained model file.")
        print("Expected files:", possible_model_paths)
        return
    
    # Create classifier instance
    classifier = WasteClassifier(model_path)

    if classifier.model is None:
        print("Failed to load model. Exiting...")
        return

    # Create detection data manager (auto-clears previous data)
    data_manager = DetectionDataManager("waste_detection_data.json", auto_clear=True)
    print(f"🗂️ Detection data will be saved to: {data_manager.data_file}")
    print(f"🔄 Starting fresh detection session")

    # Print model information
    print(f"Model successfully loaded with {len(classifier.class_display_names)} classes:")
    for i, class_name in enumerate(classifier.class_display_names):
        print(f"  {i}: {class_name}")

    # Open camera
    cap = cv2.VideoCapture(0)  # 0 = default camera
    if not cap.isOpened():
        print("Error: Could not open camera")
        return

    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("\nCamera started with automatic detection and data logging")
    print("- Press 'q' to quit")
    print("- Press 's' to save current prediction")
    print("- Press 'd' to view detection summary")

    frame_count = 0
    classify_every_n_frames = 10  # Only classify every 10 frames for performance
    prediction = None
    confidence = 0.0
    all_predictions = {}

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame from camera")
            break

        # Flip horizontally for more natural interaction
        frame = cv2.flip(frame, 1)
        frame_count += 1

        # Only run inference every N frames
        if frame_count % classify_every_n_frames == 0:
            # Extract ROI for classification (focus only on detection area)
            height, width = frame.shape[:2]
            box_width, box_height = 300, 300
            box_x = (width - box_width) // 2
            box_y = (height - box_height) // 2
            
            # Extract only the detection area for classification
            roi = frame[box_y:box_y + box_height, box_x:box_x + box_width]
            
            # Classify only the ROI
            prediction, confidence = classifier.predict(roi)
            all_predictions = classifier.get_all_predictions(roi)
            
            # Store detection data and check if it's a new category
            if prediction and confidence > 0.3:  # 30% confidence threshold
                is_new_category = data_manager.add_detection(prediction, confidence)
                
                # Print detection with indication if it's new
                if is_new_category:
                    print(f"🆕 NEW: {prediction} ({confidence:.2%})")
                else:
                    print(f"Detection: {prediction} ({confidence:.2%})")
            elif prediction:
                print(f"Low confidence detection: {prediction} ({confidence:.2%}) - Place object more clearly")

        # Draw predictions on frame
        if prediction and confidence > 0.3:  # Only show if confident enough
            display_frame = draw_predictions(frame, prediction, confidence, None)
        else:
            display_frame = draw_predictions(frame, "No Prediction", 0.0, None)
        
        # Display frame
        cv2.imshow('Plastic Waste Classification', display_frame)

        # Check for key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s') and prediction:
            save_prediction(display_frame, prediction, confidence)
        elif key == ord('d'):
            # Show current detection summary
            data_manager.print_summary()

    # Release resources
    cap.release()
    cv2.destroyAllWindows()
    
    # Print final summary
    print("\n" + "="*50)
    print("CAMERA SESSION ENDED")
    data_manager.print_summary()
    print("="*50)
    print("Camera closed")
    
    # Launch weight input GUI if categories were detected
    if data_manager.unique_categories:
        print(f"\n🎯 Launching Weight Input GUI for {len(data_manager.unique_categories)} detected categories...")
        try:
            import subprocess
            import sys
            subprocess.Popen([sys.executable, "weight_input_gui.py"])
            print("✅ Weight Input GUI launched successfully!")
        except Exception as e:
            print(f"❌ Error launching Weight Input GUI: {e}")
            print("💡 You can manually run: python weight_input_gui.py")
    else:
        print("ℹ️  No categories detected. Weight input GUI not launched.")
        print("💡 Detect some waste categories first, then the GUI will open automatically.")


if __name__ == "__main__":
    main()
