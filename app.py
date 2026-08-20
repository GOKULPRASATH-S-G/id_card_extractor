import os
import sys
import json
import re

# Web Server Imports
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
from flask_cors import CORS

# Your Existing AI/OCR Imports
from paddleocr import PaddleOCR

# --- Configuration ---
API_KEY = os.getenv('GEMINI_API_KEY', '')
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg','webp'}

# --- Initialize Flask App ---
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
CORS(app)

# --- Initialize Models ---
print("Initializing OCR engine...")
ocr_engine = None
HAS_PADDLE = False

try:
    from paddleocr import PaddleOCR
    try:
        ocr_engine = PaddleOCR(use_textline_orientation=True, lang='en')
        HAS_PADDLE = True
        print("PaddleOCR engine ready.")
    except Exception:
        ocr_engine = PaddleOCR(lang='en')
        HAS_PADDLE = True
        print("PaddleOCR engine ready.")
except Exception as e:
    print(f"PaddleOCR not installed/available ({e}). Using Gemini Multimodal Vision API directly.")

# --- Initialize Gemini AI ---
try:
    from google import genai
    ai_client = genai.Client(api_key=API_KEY)
    USE_NEW_GENAI = True
    print("Gemini AI (google-genai) configured.")
except Exception:
    import google.generativeai as genai_legacy
    genai_legacy.configure(api_key=API_KEY)
    USE_NEW_GENAI = False
    print("Gemini AI (legacy google-generativeai) configured.")

# --- Core Processing Functions ---
def extract_text_with_ocr(image_path, engine):
    if not engine or not HAS_PADDLE:
        return ""
    try:
        result = engine.ocr(image_path)
        if not result or not result[0]: return ""
        return "\n".join([line[1][0] for line in result[0]])
    except Exception as e:
        print(f"Error during OCR: {e}")
        return ""

# --- LLM Structuring Function with UPDATED PROMPT ---
def extract_business_card_details(ocr_text):
    prompt = f"""
    You are an expert AI data extractor specializing in parsing every detail from business cards.
    Your task is to analyze the raw OCR text provided below and structure it into a comprehensive and clean JSON object.
    The OCR text may contain errors or unusual line breaks. You must intelligently interpret and clean it.

    --- RAW OCR TEXT ---
    {ocr_text}
    --------------------

    **Please extract the following fields and apply these precise rules:**

    - prefix: The professional title that comes *before* the name, if present (e.g., "Prof").
    - name: The full name of the person. **Crucially, do not include prefixes like 'Prof' or suffixes like 'PhD' in this field.** (e.g., "GOPALAKRISHNAN B").
    - suffix: Any degrees or certifications that come *after* the name, if present (e.g., "PhD").
    - department: The person's primary department or main role. This is usually the first line under the name. (e.g., "Artificial Intelligence & Data Science").
    - special_designation: Any secondary role, center, or specific group listed. This is often the second line. (e.g., "Product Innovation Centre"). **If only one role/department is listed, this field MUST be `null`**.
    - organization: The name of the company or institution (e.g., "Bannari Amman Institute of Technology").
    - phone_number: The phone number, including the country code if available. Standardize the format (e.g., "+91 9994749730").
    - email: The email address.
    - website: The company website address.
    - address: The full physical address, combined into a single, well-formatted string (e.g., "Alathukombai - Post Sathyamangalam - 638 401, Erode District Tamil Nadu India").

    **Final Output Rules:**
    1.  If a field (like `prefix`, `suffix`, or `website`) is not present in the text, use `null` as its value.
    2.  Clean up any minor OCR errors or formatting issues.
    3.  Your output MUST BE ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.
    """
    
    try:
        if USE_NEW_GENAI:
            response = ai_client.models.generate_content(
                model='gemini-3.6-flash',
                contents=prompt,
            )
            response_text = response.text
        else:
            model = genai_legacy.GenerativeModel('gemini-1.5-flash-latest')
            response = model.generate_content(prompt)
            response_text = response.text

        clean_text = re.sub(r'```json\s*|\s*```', '', response_text).strip()
        return json.loads(clean_text)
    except Exception as e:
        print(f"Error during Gemini API call: {e}")
        return {"error": "Failed to get structured data from AI."}

def extract_card_details_direct_image(image_path):
    """Fallback function that sends the image directly to Gemini's visual multimodal API."""
    prompt = """
    You are an expert AI data extractor specializing in parsing every detail from business cards and ID cards.
    Your task is to analyze the provided image of a business card / ID card and structure all details into a comprehensive and clean JSON object.

    **Please extract the following fields and apply these precise rules:**

    - prefix: The professional title that comes *before* the name, if present (e.g., "Prof").
    - name: The full name of the person. **Crucially, do not include prefixes like 'Prof' or suffixes like 'PhD' in this field.** (e.g., "GOPALAKRISHNAN B").
    - suffix: Any degrees or certifications that come *after* the name, if present (e.g., "PhD").
    - department: The person's primary department or main role. This is usually the first line under the name. (e.g., "Artificial Intelligence & Data Science").
    - special_designation: Any secondary role, center, or specific group listed. This is often the second line. (e.g., "Product Innovation Centre"). **If only one role/department is listed, this field MUST be `null`**.
    - organization: The name of the company or institution (e.g., "Bannari Amman Institute of Technology").
    - phone_number: The phone number, including the country code if available. Standardize the format (e.g., "+91 9994749730").
    - email: The email address.
    - website: The company website address.
    - address: The full physical address, combined into a single, well-formatted string (e.g., "Alathukombai - Post Sathyamangalam - 638 401, Erode District Tamil Nadu India").

    **Final Output Rules:**
    1. If a field (like `prefix`, `suffix`, or `website`) is not present in the text, use `null` as its value.
    2. Clean up any formatting issues or minor errors.
    3. Your output MUST BE ONLY a valid JSON object. Do not include any other text, explanations, or markdown formatting.
    """

    try:
        with open(image_path, 'rb') as f:
            image_bytes = f.read()

        ext = image_path.rsplit('.', 1)[-1].lower()
        mime_type = 'image/png' if ext == 'png' else 'image/jpeg'

        if USE_NEW_GENAI:
            from google.genai import types
            response = ai_client.models.generate_content(
                model='gemini-3.6-flash',
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                    prompt
                ]
            )
            response_text = response.text
        else:
            from PIL import Image
            img = Image.open(image_path)
            model = genai_legacy.GenerativeModel('gemini-1.5-flash-latest')
            response = model.generate_content([img, prompt])
            response_text = response.text

        clean_text = re.sub(r'```json\s*|\s*```', '', response_text).strip()
        return json.loads(clean_text)
    except Exception as e:
        print(f"Error during Gemini visual API call: {e}")
        return {"error": f"Failed to get structured data from AI: {e}"}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- API Endpoints ---
@app.route('/')
def index():
    """Renders the main upload page."""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handles the file upload and processing."""
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            ocr_text = extract_text_with_ocr(filepath, ocr_engine)
            if ocr_text:
                extracted_data = extract_business_card_details(ocr_text)
                if not extracted_data or "error" in extracted_data:
                    # Fallback to direct visual extraction if text extraction failed
                    extracted_data = extract_card_details_direct_image(filepath)
            else:
                # Fallback to direct visual extraction if local OCR returned empty string
                print("Local OCR returned empty/failed. Using Gemini Visual Extraction...")
                extracted_data = extract_card_details_direct_image(filepath)
            
            return jsonify(extracted_data)

        except Exception as e:
            return jsonify({"error": f"An unexpected error occurred: {e}"}), 500
        finally:
            try:
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception as cleanup_err:
                print(f"Cleanup warning (non-fatal): Could not remove temporary file {filepath}: {cleanup_err}")
    else:
        return jsonify({"error": "File type not allowed"}), 400

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- Run the App ---
if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)