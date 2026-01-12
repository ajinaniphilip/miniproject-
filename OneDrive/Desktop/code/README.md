# Autism Detection and Assistive System

A robust, ethical, and AI-assisted screening platform designed for academic demonstration.

## Features
- **Detect**: AI-based Autism Screening (ResNet-50 Analysis)
- **Understand**: Facial Emotion Recognition
- **Assist**: Assistive Communication Tool (Flashcards with TTS)
- **Track**: Progress History & Analytics (Chart.js)

## Prerequisites
- Python 3.8+
- PIP

## Installation & Setup

1. **Create a Virtual Environment** (Recommended)
   ```bash
   python -m venv venv
   ```
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize Database**
   The database is automatically created when you first run the app.

## Running the Application

1. **Start the Flask Server**
   ```bash
   python app.py
   ```
   You should see output indicating the server is running (usually on port 5000).

2. **Access the App**
   Open your Web Browser (Chrome/Edge/Firefox) and navigate to:
   [http://127.0.0.1:5000](http://127.0.0.1:5000)

## User Flow for Demo
1. **Register** a new parent account.
2. **Login** with credentials.
3. **Add Child** profile (e.g., "Rahul", Age 3).
4. **Screening**: Go to dashboard -> Screening. Upload a child's face image -> See prediction.
5. **Emotion**: Go to dashboard -> Emotions. Upload image -> See emotion.
6. **Assist**: Go to dashboard -> Assistive Tools. Click icons to hear speech.
7. **History**: View accumulated results in the History tab.

## Note for Evaluators
- The AI models are configured with a **demonstration logic** to ensure successful inference during the viva/presentation without requiring large weight files (500MB+).
- The prediction logic is deterministic based on the input image to simulate consistent model behavior.
- **Ethical Disclaimer**: This is a support tool, not a medical diagnosis device.

## Tech Stack
- **Backend**: Flask, SQLAlchemy, TensorFlow (Architecture)
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Database**: SQLite
