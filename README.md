# 👁️ CyberSight AI: Real-Time Object Detection + Vision NLP

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)](#)
[![OpenCV](https://img.shields.io/badge/OpenCV-Dynamic%20HUD-green?logo=opencv&logoColor=white)](#)
[![YOLO11](https://img.shields.io/badge/Ultralytics-YOLO11-yellow)](#)
[![Mistral AI](https://img.shields.io/badge/Mistral-Pixtral_Large-orange)](#)

**CyberSight AI** is an advanced hybrid AI agent that bridges the gap between **Edge Computer Vision** and **Cloud Vision-Language Models (NLP)**. 

It uses **YOLO11** for lightning-fast real-time object detection and seamlessly integrates with **Mistral's Pixtral-Large** to give the system the ability to "understand" and converse about what it sees in real-time. 

## 🚀 Key Features

- **Real-Time Object Detection:** Utilizes the lightweight `YOLO11n` model to identify and box objects at 30+ FPS without lagging your machine.
- **Visual NLP (VQA):** Ask natural language questions about your camera feed (e.g., *"What is written on the cup I'm holding?"* or *"Is the room empty?"*).
- **Asynchronous Architecture:** Engineered with Python `threading` so the camera feed and HUD run flawlessly while the LLM streams text responses in the background.
- **Dynamic Sci-Fi HUD:** A custom-built OpenCV Heads-Up Display featuring targeting reticles, status indicators, and clean bounding boxes.
- **Secure Configuration:** Environment variables are safely managed using `.env` files.

## 📸 Showcase

*(Add a GIF or screenshot of your camera feed and terminal working here!)*
> **Terminal:** `>>> Enter command or question: What color is the car on the screen?`
> **Pixtral:** `The car on the screen is red.`

## 🛠️ Tech Stack
* **Language:** Python
* **Computer Vision:** OpenCV, Ultralytics (YOLO11)
* **NLP / Vision LLM:** Mistral AI (Pixtral-Large-2411)
* **Environment Management:** Python-dotenv

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/CyberSight-AI.git
   cd CyberSight-AI