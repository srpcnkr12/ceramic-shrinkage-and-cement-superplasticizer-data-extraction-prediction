#!/usr/bin/env python3
"""
Vision-based data extraction for graphs, charts, and images in PDF documents
Uses Gemini Vision API to extract numerical data from visual elements
"""

import os
import io
import base64
import json
import requests
import fitz  # PyMuPDF
from PIL import Image
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

def extract_images_from_pdf(pdf_content):
    """
    Extract all images from PDF that might contain graphs/charts
    Returns list of (image_data, page_num, image_index) tuples
    """
    images = []
    
    try:
        # Open PDF
        if hasattr(pdf_content, 'read'):
            doc = fitz.open(stream=pdf_content.read(), filetype="pdf")
            pdf_content.seek(0)  # Reset stream position
        else:
            doc = fitz.open(pdf_content)
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            image_list = page.get_images()
            
            for img_index, img in enumerate(image_list):
                try:
                    # Get the XREF of the image
                    xref = img[0]
                    
                    # Extract the image
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image_ext = base_image["ext"]
                    
                    # Convert to PIL Image for processing
                    image = Image.open(io.BytesIO(image_bytes))
                    
                    # Filter images by size (likely to be graphs/charts)
                    width, height = image.size
                    if width > 200 and height > 150:  # Filter small images
                        # Convert to base64 for API
                        buffered = io.BytesIO()
                        image.save(buffered, format="PNG")
                        img_base64 = base64.b64encode(buffered.getvalue()).decode()
                        
                        images.append({
                            'image_data': img_base64,
                            'page_num': page_num + 1,
                            'image_index': img_index,
                            'width': width,
                            'height': height,
                            'format': image_ext
                        })
                        
                except Exception as e:
                    print(f"Error extracting image {img_index} from page {page_num + 1}: {e}")
                    continue
        
        doc.close()
        return images
        
    except Exception as e:
        print(f"Error processing PDF for image extraction: {e}")
        return []

def analyze_image_with_gemini(image_base64, context_text=""):
    """
    Analyze image using Gemini Vision API to extract ceramics/materials data (Google Cloud credits)
    """
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GOOGLE_API_KEY}"
    
    prompt = f"""
    You are a specialized materials science data extraction system. Analyze this image which is from a ceramics research paper.

    Context from paper: {context_text[:500] if context_text else "No context provided"}

    Extract ALL numerical data, measurements, and material properties visible in this image. Look for:

    1. **Graphs/Charts**: Temperature curves, shrinkage plots, stress-strain curves, XRD patterns
    2. **Tables**: Material compositions, test results, processing parameters
    3. **Microscopy Images**: Grain sizes, phase distributions, microstructural features
    4. **Technical Diagrams**: Processing steps, equipment parameters

    Output ONLY a JSON object with these exact fields:

    {{
    "image_type": "graph|table|microscopy|diagram|other",
    "extracted_data": {{
        "temperatures": ["1200°C", "1400°C", ...],
        "shrinkage_values": ["12.5%", "15.2%", ...],
        "densities": ["95.2%", "98.7%", ...],
        "mechanical_properties": ["350 MPa", "2.1 GPa", ...],
        "grain_sizes": ["500 nm", "2.5 μm", ...],
        "compositions": ["Al2O3: 90%", "ZrO2: 10%", ...],
        "processing_parameters": ["heating rate: 10°C/min", ...],
        "time_values": ["2 hours", "5 min", ...],
        "other_measurements": ["any other numerical data"]
    }},
    "table_data": [
        {{"parameter": "Temperature", "value": "1600°C", "unit": "°C"}},
        {{"parameter": "Shrinkage", "value": "12.5", "unit": "%"}}
    ],
    "graph_data": {{
        "x_axis": "Temperature (°C)",
        "y_axis": "Shrinkage (%)",
        "data_points": [
            {{"x": 1200, "y": 8.5}},
            {{"x": 1400, "y": 12.3}}
        ]
    }},
    "material_properties": {{
        "density": "3.8 g/cm³",
        "porosity": "15%",
        "grain_size": "2.1 μm",
        "strength": "450 MPa"
    }},
    "processing_conditions": {{
        "sintering_temp": "1600°C",
        "heating_rate": "10°C/min",
        "soaking_time": "2h",
        "atmosphere": "air"
    }},
    "quality_score": 0.95,
    "confidence": "high|medium|low",
    "description": "Brief description of what the image shows"
    }}

    If no data is extractable, return empty arrays/objects but maintain the JSON structure.
    """

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    },
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": image_base64
                        }
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "topK": 32,
            "topP": 0.8,
            "maxOutputTokens": 4096
        }
    }

    try:
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        
        if response.status_code == 200:
            result = response.json()
            if "candidates" in result and len(result["candidates"]) > 0:
                response_text = result["candidates"][0]["content"]["parts"][0]["text"]
                
                # Extract JSON from response
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                
                if json_start >= 0 and json_end > 0:
                    json_str = response_text[json_start:json_end]
                    try:
                        return json.loads(json_str)
                    except json.JSONDecodeError as e:
                        print(f"JSON parsing error: {e}")
                        return None
        else:
            print(f"API error: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            return None
            
    except Exception as e:
        print(f"Vision API error: {e}")
        return None

def process_pdf_with_vision(pdf_content, text_content="", file_name=""):
    """
    Process PDF to extract both text and visual data
    """
    print(f"Processing PDF with vision analysis: {file_name}")
    
    # Extract images from PDF
    images = extract_images_from_pdf(pdf_content)
    print(f"Found {len(images)} potential graphs/charts in PDF")
    
    all_vision_data = []
    
    for i, img_info in enumerate(images):
        print(f"Analyzing image {i+1}/{len(images)} (Page {img_info['page_num']}, {img_info['width']}x{img_info['height']})")
        
        # Analyze image with context
        vision_result = analyze_image_with_gemini(
            img_info['image_data'], 
            context_text=text_content
        )
        
        if vision_result:
            vision_result['source_info'] = {
                'page_number': img_info['page_num'],
                'image_index': img_info['image_index'],
                'dimensions': f"{img_info['width']}x{img_info['height']}",
                'file_name': file_name
            }
            all_vision_data.append(vision_result)
            print(f"  ✅ Extracted data from image {i+1}")
        else:
            print(f"  ❌ Failed to extract data from image {i+1}")
    
    return all_vision_data

def merge_text_and_vision_data(text_data, vision_data):
    """
    Merge extracted text data with vision-extracted data
    """
    if not vision_data:
        return text_data
    
    # Create enhanced data structure
    enhanced_data = text_data.copy()
    enhanced_data['vision_extracted_data'] = vision_data
    
    # Merge specific fields where vision provides additional data
    vision_temperatures = []
    vision_shrinkage = []
    vision_densities = []
    vision_mechanical = []
    
    for vision_item in vision_data:
        extracted = vision_item.get('extracted_data', {})
        vision_temperatures.extend(extracted.get('temperatures', []))
        vision_shrinkage.extend(extracted.get('shrinkage_values', []))
        vision_densities.extend(extracted.get('densities', []))
        vision_mechanical.extend(extracted.get('mechanical_properties', []))
        
        # Merge table data if available
        table_data = vision_item.get('table_data', [])
        if table_data:
            enhanced_data['vision_table_data'] = enhanced_data.get('vision_table_data', []) + table_data
        
        # Merge graph data
        graph_data = vision_item.get('graph_data', {})
        if graph_data:
            enhanced_data['vision_graph_data'] = enhanced_data.get('vision_graph_data', [])
            enhanced_data['vision_graph_data'].append(graph_data)
    
    # Update existing fields with vision data
    if vision_temperatures:
        current_temp = enhanced_data.get('Sintering Temperature (°C)', "")
        enhanced_data['Sintering Temperature (°C)'] = f"{current_temp}, {', '.join(vision_temperatures)}".strip(", ")
    
    if vision_shrinkage:
        current_shrinkage = enhanced_data.get('Linear Shrinkage (%)', "")
        enhanced_data['Linear Shrinkage (%)'] = f"{current_shrinkage}, {', '.join(vision_shrinkage)}".strip(", ")
    
    if vision_densities:
        current_density = enhanced_data.get('Final Sintered Density (%)', "")
        enhanced_data['Final Sintered Density (%)'] = f"{current_density}, {', '.join(vision_densities)}".strip(", ")
    
    if vision_mechanical:
        current_strength = enhanced_data.get('Flexural Strength (MPa)', "")
        enhanced_data['Flexural Strength (MPa)'] = f"{current_strength}, {', '.join(vision_mechanical)}".strip(", ")
    
    return enhanced_data

# Test function
if __name__ == "__main__":
    # Test with a sample PDF
    test_pdf = "Output/text_files/liu2015.txt"  # We'll use text for testing
    if os.path.exists(test_pdf):
        print("Vision extraction module loaded successfully!")
        print("Ready to extract data from graphs and images in PDFs.")
    else:
        print("Vision extraction module loaded. Test file not found but module is ready.")