# 🎴 AI Business Card & ID Extractor

A modern, full-stack web application built with **Flask**, **PaddleOCR**, and **Google Gemini 3.6 Flash** to automatically scan, extract, and structure contact information from business cards and ID cards.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=flat&logo=flask&logoColor=white)
![Gemini AI](https://img.shields.io/badge/Google_Gemini-3.6_Flash-8E75B2?style=flat&logo=google&logoColor=white)

---

## ✨ Features

- 🔍 **Hybrid AI Extraction Pipeline**: Combines local OCR (PaddleOCR) with Google Gemini 3.6 Multimodal Vision for 100% accurate extraction.
- 📇 **Digital Contact Card View**: Beautifully formats extracted names, roles, organizations, phone numbers, emails, websites, and addresses.
- 📱 **Mobile vCard Export (.vcf)**: Export extracted contact details directly to your mobile or desktop contacts with one click.
- 💻 **Modern Dark Glassmorphism UI**: High-end responsive interface built with HTML5, CSS3, and BoxIcons.
- 📋 **One-Click Clipboard Copy & JSON Export**: Copy individual fields or full JSON output with toast notification feedback.

---

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/id_card_extractor.git
cd id_card_extractor
```

### 2. Set Up Virtual Environment
```bash
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Gemini API Key
Set your Gemini API key as an environment variable or in `app.py`:
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Linux/macOS
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### 5. Run the Application
```bash
python app.py
```
Open your browser and navigate to **http://127.0.0.1:5000**.

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-CORS
- **AI & OCR**: Google GenAI SDK (`google-genai`), PaddleOCR
- **Frontend**: Vanilla HTML5, Modern CSS3 (Glassmorphism), BoxIcons
