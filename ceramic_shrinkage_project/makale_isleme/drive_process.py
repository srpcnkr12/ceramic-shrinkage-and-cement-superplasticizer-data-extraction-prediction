import os
import json
import pandas as pd
import requests
# import shutil  # Unused - removed

# import PyPDF2  # Unused - removed
import re
import io
import fitz  # PyMuPDF
import pickle
import traceback
from langchain.docstore.document import Document
from rag_integration import ingest_documents

VECTORSTORE_PATH = "./vectorstore"


# Drive–process.py’nin başında
# add these right below your existing imports
from rag_integration import ingest_documents, get_context_for_queries  # get_relevant_chunks unused
from vision_extraction import process_pdf_with_vision, merge_text_and_vision_data  # Re-enabled with Cloud credits
import pandas as pd  # pandas ekle





from dotenv import load_dotenv
import time
from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials  # Unused - removed
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Gerekli izinler
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# .env dosyasından API anahtarını yükle
load_dotenv()
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
# API anahtarını ayarla - doğrudan HTTP istekleri kullanılacak

# Google Drive klasör ID'si
FOLDER_ID = "1kmAV4a_M6CQ3UESpuhynFTma3CEOUdrG"  # Drive'daki klasör ID'sini buraya girin

# Çıktı klasörü
OUTPUT_FOLDER = "output"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Log dosyası
LOG_FILE = os.path.join(OUTPUT_FOLDER, "process_log.txt")

def log_message(message):
    """Mesajı hem ekrana yazdır hem de log dosyasına kaydet"""
    print(message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {message}\n")

# ─── RAG için kullanacağımız tüm shrinkage-temelli sorgular ───  
RAG_QUERIES = [
    # Doğrudan shrinkage anahtar kelimeleri
    "linear shrinkage percentage", "volumetric shrinkage percentage", "dimensional change measurement",
    "sintering shrinkage values", "shrinkage percentage results", "firing shrinkage data",
    "contraction percentage", "shrinkage behavior results", "shrinkage rate measurement",
    "shrinkage measurement results", "shrinkage calculation values",

    # Ölçüm anahtar kelimeleri
    "measured dimensions before after", "green vs sintered dimensions", "dimensional analysis results",
    "before and after sintering measurements", "length change percentage", "thickness change values",
    "image analysis shrinkage", "caliper measurement shrinkage", "shrinkage formula calculation",
    "percentage reduction measurement", "sintering densification shrinkage",

    # Bağlamsal anahtar kelimeler
    "densification with shrinkage", "compaction shrinkage behavior", "sintering kinetics shrinkage", "TLPS shrinkage",
    "liquid phase sintering shrinkage", "shrinkage control methods", "dimensional stability shrinkage",
    "grain coarsening shrinkage", "microstructural evolution shrinkage", "firing profile shrinkage",
    "thermal shrinkage behavior",

    # Teknik/additif stratejileri
    "shrinkage inhibitor effectiveness", "zero-shrinkage strategy results", "compensation method shrinkage",
    "aluminum-assisted expansion shrinkage", "pore former shrinkage reduction",
    "porosity control shrinkage technique", "dilatometric analysis shrinkage", "isotropic shrinkage measurement",
    "anisotropic shrinkage measurement", "shape retention shrinkage strategy",
    
    # Spesifik değer odaklı sorgular
    "shrinkage values table", "shrinkage results figure", "shrinkage percentage data",
    "sintering temperature shrinkage relationship", "particle size shrinkage effect",
    "additive shrinkage influence", "time shrinkage correlation", "density shrinkage relationship"
]

# Shrinkage ile ilgili anahtar kelime grupları
SHRINKAGE_DIRECT_KEYWORDS = [
    "linear shrinkage", "volumetric shrinkage", "dimensional change", "sintering shrinkage",
    "shrinkage percentage", "firing shrinkage", "contraction", "shrinkage behavior",
    "shrinkage rate", "shrinkage measurement", "shrinkage calculation"
]

SHRINKAGE_MEASUREMENT_KEYWORDS = [
    "measured dimensions", "green vs sintered", "dimensional analysis", 
    "before and after sintering", "length change", "thickness change", "image analysis", 
    "caliper measurement", "shrinkage formula", "% reduction", "sintering densification behavior"
]

SHRINKAGE_CONTEXTUAL_KEYWORDS = [
    "densification", "compaction behavior", "sintering kinetics", "TLPS", 
    "liquid phase sintering", "shrinkage control", "dimensional stability", 
    "grain coarsening", "microstructural evolution", "firing profile", "thermal shrinkage"
]

SHRINKAGE_ADDITIVES_TECHNIQUES = [
    "shrinkage inhibitor", "zero-shrinkage strategy", "compensation method", 
    "aluminum-assisted expansion", "pore former to reduce shrinkage", 
    "porosity control technique", "dilatometric analysis", "isotropic shrinkage", 
    "anisotropic shrinkage", "shape retention strategy"
]

SHRINKAGE_REGEX_PATTERNS = [
    r"shrinkage\s+was\s+calculated", 
    r"compared\s+to\s+green\s+dimensions",
    r"(reduction|decrease)\s+of\s+\d+(\.\d+)?\s*%",
    r"resulted\s+in\s+a\s+shrinkage",
    r"length\s+change\s+after\s+sintering",
    r"contraction\s+occurred"
]

# None olmayan değerleri filtreleyen yardımcı fonksiyon

def clean_json_string(json_str):
    """JSON string'indeki geçersiz kontrol karakterlerini temizler"""
    # ASCII kontrol karakterlerini temizle (0-31 arası, tab ve yeni satır hariç)
    # Tab (9) ve yeni satır (10) karakterlerini koru
    cleaned = ""
    for char in json_str:
        if ord(char) >= 32 or ord(char) in [9, 10]:
            cleaned += char
        else:
            cleaned += " "  # Kontrol karakterlerini boşlukla değiştir
    
    return cleaned

def expand_single_result_to_multiple_rows(result):
    """
    Tek bir sonucu çoklu satırlara böler - çoklu değerler için
    """
    if not result:
        return [result]
    
    # Çoklu değer içerebilecek alanlar
    multi_value_fields = {
        'Sintering Temperature (°C)': 'temperature',
        'Soaking Time (min or h)': 'time', 
        'Heating Rate (°C/min)': 'heating_rate',
        'Cooling Rate (°C/min)': 'cooling_rate',
        'Primary Particle Size (µm or nm)': 'particle_size',
        'Linear Shrinkage (%)': 'shrinkage',
        'Volumetric Shrinkage (%)': 'vol_shrinkage',
        'Final Sintered Density (%)': 'density',
        'Flexural Strength (MPa)': 'strength'
    }
    
    # Her alan için değerleri çıkar
    field_values = {}
    max_count = 1
    
    for field, key in multi_value_fields.items():
        value = result.get(field, "")
        if not value or value == "nan" or pd.isna(value):
            field_values[field] = [""]
            continue
            
        # String'e dönüştür ve temizle
        value_str = str(value).strip()
        
        # Virgül, noktalı virgül ile ayrılmış değerleri bul
        if ',' in value_str:
            values = [v.strip() for v in value_str.split(',') if v.strip()]
        elif ';' in value_str:
            values = [v.strip() for v in value_str.split(';') if v.strip()]
        else:
            values = [value_str]
        
        # Boş değerleri filtrele
        values = [v for v in values if v and v != "nan"]
        if not values:
            values = [""]
            
        field_values[field] = values
        max_count = max(max_count, len(values))
    
    # Eğer tüm alanlar tek değer içeriyorsa, orijinal sonucu döndür
    if max_count == 1:
        return [result]
    
    # Çoklu satır oluştur
    expanded_results = []
    
    for i in range(max_count):
        new_result = result.copy()
        
        # Her alan için uygun değeri seç
        for field, values in field_values.items():
            if i < len(values):
                new_result[field] = values[i]
            else:
                # Eğer bu alan için yeterli değer yoksa boş bırak
                new_result[field] = ""
        
        expanded_results.append(new_result)
    
    return expanded_results



def reset_vectorstore():
    """Vektör veritabanını sıfırlar"""
    # Sabit bir vektör veritabanı yolu kullan
    vectorstore_path = "./vectorstore"
    
    # Eğer klasör varsa içeriğini temizle ama klasörü silme
    if os.path.exists(vectorstore_path):
        print(f"Vektör veritabanı kontrol ediliyor: {vectorstore_path}")
        try:
            # Sadece SQLite dosyasını kontrol et ve gerekirse sil
            sqlite_file = os.path.join(vectorstore_path, "chroma.sqlite3")
            if os.path.exists(sqlite_file):
                os.remove(sqlite_file)
                print("Vektör veritabanı sıfırlandı")
        except Exception as e:
            print(f"Vektör veritabanı sıfırlama hatası: {e}")
    
    # Klasörün var olduğundan emin ol
    os.makedirs(vectorstore_path, exist_ok=True)
    os.chmod(vectorstore_path, 0o777)  # Tam izin ver
    
    # Vektör veritabanı yolunu güncelle (değişmeyecek)
    global VECTORSTORE_PATH
    VECTORSTORE_PATH = vectorstore_path
    
    # Vektör veritabanı yolunu yazdır
    print(f"Vektör veritabanı yolu: {VECTORSTORE_PATH}")
    
    return True


def safe_join(items, separator=", "):
    """None değerlerini filtreleyerek güvenli bir şekilde join yapar"""
    if not items:
        return ""
    
    # None olmayan öğeleri filtrele ve stringe dönüştür
    safe_items = [str(item) for item in items if item is not None]
    return separator.join(safe_items)

# Google Drive servisine bağlanma fonksiyonu
def get_drive_service():
    """Google Drive API servisine bağlanır"""
    creds = None
    
    # Token varsa yükle
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # Eğer geçerli kimlik bilgileri yoksa veya geçerli değilse
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Tokeni kaydet
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    # Drive API servisini oluştur
    return build('drive', 'v3', credentials=creds)

# Klasördeki dosyaları listeleme fonksiyonu
def get_files_from_folder(service, folder_id):
    """Belirtilen klasördeki tüm dosyaları listeler"""
    results = service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        pageSize=20,  # Process more files - back to normal
        fields="files(id, name, mimeType)"
    ).execute()
    
    return results.get('files', [])

# Metni akıllı şekilde kısaltma fonksiyonu
def section_based_truncate(text, max_length=100000):
    if len(text) <= max_length:
        return text
        
    log_message(f"Metin çok uzun: {len(text)} karakter. Bölüm tabanlı kısaltma uygulanıyor...")
    
    # Yaygın bölüm başlıklarını tanımla
    section_patterns = [
        r"(?i)abstract", 
        r"(?i)introduction", 
        r"(?i)experimental(?:.*?)(?:procedure|method|setup)", 
        r"(?i)materials and methods",
        r"(?i)results(?:.*?)(?:discussion)?", 
        r"(?i)discussion", 
        r"(?i)conclusion"
    ]
    
    # Metni paragraf veya bölümlere ayır
    paragraphs = text.split("\n")
    
    # Kritik bölümleri tanımla
    important_sections = ["materials and methods", "results", "discussion", "conclusion"]
    
    # İlk olarak önemli bölümlerdeki "shrinkage" ile ilgili paragrafları bul
    shrinkage_related_paragraphs = []
    section_name = ""
    
    for i, para in enumerate(paragraphs):
        # Bölüm başlığını kontrol et
        for pattern in section_patterns:
            if re.search(pattern, para, re.IGNORECASE):
                section_match = re.search(pattern, para, re.IGNORECASE)
                section_name = section_match.group(0).lower()
                break
        
        # Paragrafta shrinkage ile ilgili kelimeler var mı kontrol et
        shrinkage_keywords = (SHRINKAGE_DIRECT_KEYWORDS + SHRINKAGE_MEASUREMENT_KEYWORDS + 
                             SHRINKAGE_CONTEXTUAL_KEYWORDS + SHRINKAGE_ADDITIVES_TECHNIQUES)
        
        has_shrinkage_keywords = any(keyword.lower() in para.lower() for keyword in shrinkage_keywords)
        
        # Regex kalıplarını kontrol et
        has_shrinkage_regex = any(re.search(pattern, para, re.IGNORECASE) for pattern in SHRINKAGE_REGEX_PATTERNS)
        
        # Eğer önemli bir bölümdeyse ve shrinkage ile ilgiliyse, bu paragrafı kaydet
        if any(section in section_name for section in important_sections) and (has_shrinkage_keywords or has_shrinkage_regex):
            shrinkage_related_paragraphs.append((i, para))
    
    # Sonuç bölümünü bul ve koru
    conclusion_text = ""
    conclusion_found = False
    
    for i, para in enumerate(paragraphs):
        if re.search(r"(?i)conclusion", para) and len(para) < 100:
            conclusion_found = True
            # Sonuç bölümünden sonraki paragrafları topla (maksimum 20 paragraf)
            conclusion_paragraphs = paragraphs[i:min(i+20, len(paragraphs))]
            conclusion_text = "\n".join(conclusion_paragraphs)
            break
    
    # Metnin başlangıç kısmını al (özet ve giriş için)
    start_length = max(20000, (max_length - len(conclusion_text)) // 3)
    start_text = text[:start_length]
    
    # Kritik paragrafları birleştir
    critical_paragraphs_text = ""
    if shrinkage_related_paragraphs:
        # Paragrafları orijinal sırayla al ama en fazla max_length/3 kadar
        max_critical_length = max_length // 3
        critical_text = []
        current_length = 0
        
        for _, para in shrinkage_related_paragraphs:  # idx unused - replaced with _
            if current_length + len(para) <= max_critical_length:
                critical_text.append(para)
                current_length += len(para)
            else:
                break
        
        critical_paragraphs_text = "\n\n".join(critical_text)
    
    # Orta kısımdan örneklem al (eğer hala alan kaldıysa)
    remaining_length = max_length - len(start_text) - len(critical_paragraphs_text) - len(conclusion_text)
    middle_text = ""
    
    if remaining_length > 5000:
        middle_start = start_length + (len(text) - start_length - remaining_length) // 2
        middle_text = text[middle_start:middle_start + remaining_length]
    
    # Tüm kısımları birleştir
    truncated_text = start_text
    
    if critical_paragraphs_text:
        truncated_text += "\n\n--- SHRINKAGE RELATED CONTENT ---\n\n" + critical_paragraphs_text
    
    if middle_text:
        truncated_text += "\n\n--- GENERAL CONTENT ---\n\n" + middle_text
    
    # Sonuç kısmı varsa ekle
    if conclusion_found:
        truncated_text += "\n\n--- CONCLUSION ---\n\n" + conclusion_text
    
    log_message(f"Metin {len(truncated_text)} karaktere kısaltıldı (başlangıç, shrinkage ilgili içerik ve sonuç korundu)")
    return truncated_text

# PDF içeriğinden metin çıkarma fonksiyonu
def extract_text_from_pdf(pdf_content):
    """
    PyMuPDF ile PDF içeriğinden metin çıkarır.
    pdf_content: bytes veya file-like objesi (io.BytesIO gibi)
    """
    try:
        # Eğer pdf_content bir BytesIO ise doğrudan açabiliyoruz:
        doc = fitz.open(stream=pdf_content.read(), filetype="pdf")
    except AttributeError:
        # Aksi halde path ile açma denemesi
        doc = fitz.open(pdf_content)

    full_text = []
    for page in doc:
        # sayfa düz metnini al
        text = page.get_text("text")
        full_text.append(text)
    doc.close()
    return "\n".join(full_text)


# Makaleyi işleme fonksiyonu
def process_article_with_gemini(text, file_name):
    """Process article text using Gemini API via direct HTTP request with Excel-aligned schema"""
    print(f"Processing with Gemini: {file_name}")
    
    # Truncate text if too long
    if len(text) > 100000:
        print(f"Text too long: {len(text)} characters. Truncating to 100000 characters.")
        text = text[:100000]
    
    # API endpoint for Vertex AI (uses your $300 credits)
    # Note: You'll need to set PROJECT_ID and REGION in .env file
    # PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "your-project-id")  # Unused - removed
    # REGION = os.getenv("GOOGLE_CLOUD_REGION", "us-central1")  # Unused - removed
    
    # For now, keep using AI Studio but with higher limits after upgrade
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GOOGLE_API_KEY}"
    
    # Correlation-focused prompt for better data extraction
    prompt = f"""
    You are a specialized ceramics data extraction system focused on identifying CORRELATIONS between processing parameters and shrinkage behavior.
    
    CRITICAL MISSION: Extract data that will help identify relationships between:
    - Sintering temperature ↔ Linear shrinkage
    - Particle size ↔ Shrinkage behavior  
    - Additive type/amount ↔ Shrinkage control
    - Sintering time ↔ Densification and shrinkage
    
    EXTRACTION RULES:
    1. Extract ONLY ONE specific value per field representing ONE unique experiment
    2. Prioritize experiments with CLEAR shrinkage measurements
    3. Focus on QUANTITATIVE values that can be correlated
    4. If multiple experiments exist, choose the one with MOST COMPLETE data
    5. Extract ONLY from this paper: {file_name}
    
    Paper text: {text}

    ### Correlation-Focused JSON Schema (SINGLE VALUES ONLY):

    CRITICAL: Extract quantitative values that enable correlation analysis.

    {{
    "Material Name": "Primary material name (e.g., 'Al2O3', 'ZrO2-Al2O3') - SINGLE VALUE ONLY",
    "Primary Phase Composition": "Main phase composition (e.g., 'Al2O3', '90% Al2O3') - SINGLE VALUE ONLY",
    "Secondary Phases": "Main secondary phase (e.g., 'SiC', 'ZrO2') - SINGLE VALUE ONLY",
    "Sintering Additive Type": "CRITICAL FOR CORRELATION: Type of additive (e.g., 'MgO', 'Y2O3') - EXACT TYPE NEEDED",
    "Sintering Additive Amount (%)": "CRITICAL FOR CORRELATION: Percentage amount (e.g., '2', '0.5') - EXACT AMOUNT NEEDED",
    "Metal Content": "Metal content description - SINGLE VALUE ONLY",
    "Primary Particle Size (µm or nm)": "CRITICAL FOR CORRELATION: Particle size (e.g., '0.5 µm', '100 nm') - EXACT VALUE NEEDED",
    "Particle Size Distribution (D10, D50, D90)": "D50 value only (e.g., '0.5') - SINGLE VALUE ONLY",
    "Particle Morphology": "Shape description (e.g., 'spherical', 'irregular') - SINGLE VALUE ONLY",
    "Multimodal Distribution Type": "Distribution type (e.g., 'bimodal', 'unimodal') - SINGLE VALUE ONLY",
    "Sintering Temperature (°C)": "CRITICAL FOR CORRELATION: Single temperature value (e.g., '1600', '1400') - EXACT VALUE NEEDED",
    "Heating Rate (°C/min)": "Single heating rate (e.g., '10', '5') - SINGLE VALUE ONLY",
    "Soaking Time (min or h)": "CRITICAL FOR CORRELATION: Single soaking time (e.g., '2 h', '30 min') - EXACT VALUE NEEDED",
    "Cooling Rate (°C/min)": "Single cooling rate (e.g., '5', '10') - SINGLE VALUE ONLY",
    "Sintering Atmosphere": "Single atmosphere (e.g., 'air', 'vacuum', 'argon') - SINGLE VALUE ONLY",
    "Sintering Profile Type": "Single profile type (e.g., 'conventional', 'SPS', 'microwave') - SINGLE VALUE ONLY",
    "Binder Type and Concentration": "Single binder details (e.g., 'PVA 2%', 'starch 1%') - SINGLE VALUE ONLY",
    "Forming Method": "Single method (e.g., 'pressing', 'slip casting', 'injection molding') - SINGLE VALUE ONLY",
    "Green Density (%)": "Single green density percentage (e.g., '55', '60') - SINGLE VALUE ONLY",
    "Green Strength (Pa)": "Single green strength value (e.g., '2.5 MPa', '1500 Pa') - SINGLE VALUE ONLY",
    "Homogenization Time/Method": "Single homogenization detail (e.g., '2h ball milling', '30min mixing') - SINGLE VALUE ONLY",
    "Linear Shrinkage (%)": "CRITICAL FOR CORRELATION: Single shrinkage percentage (e.g., '12.5', '8.2') - MOST IMPORTANT FIELD",
    "Volumetric Shrinkage (%)": "Single volumetric shrinkage (e.g., '35', '30') - SINGLE VALUE ONLY",
    "Initial Density (%)": "Single initial density (e.g., '60', '55') - SINGLE VALUE ONLY",
    "Final Sintered Density (%)": "CRITICAL FOR CORRELATION: Single final density (e.g., '98.5', '95') - VALIDATES SHRINKAGE DATA",
    "Final Porosity (%)": "Single final porosity (e.g., '5', '2') - SINGLE VALUE ONLY",
    "Grain Size (µm or nm)": "Single grain size (e.g., '2.1 µm', '500 nm') - SINGLE VALUE ONLY",
    "Flexural Strength (MPa)": "Single flexural strength (e.g., '350', '300') - SINGLE VALUE ONLY",
    "Compressive Strength (MPa)": "Single compressive strength (e.g., '1200', '1000') - SINGLE VALUE ONLY",
    "Hardness": "Single hardness with units (e.g., '15 GPa', '1800 HV') - SINGLE VALUE ONLY",
    "Fracture Toughness": "Single fracture toughness (e.g., '4.5 MPa·m^0.5') - SINGLE VALUE ONLY",
    "Phase_1_Name": "First phase name (e.g., 'Al2O3')",
    "Phase_1_Amount (%)": "First phase percentage (e.g., '90')",
    "Phase_2_Name": "Second phase name (e.g., 'ZrO2')",
    "Phase_2_Amount (%)": "Second phase percentage (e.g., '10')",
    "Number of Phases Identified": "Number of phases (e.g., '2', '3')",
    "Crystallinity (%)": "Crystallinity percentage (e.g., '95')",
    "Amorphous Content (%)": "Amorphous content (e.g., '5')",
    "2θ Values": "XRD 2-theta values (e.g., '25.6, 37.8, 43.4')",
    "Intensity Values": "XRD intensity values (e.g., '100, 75, 60')",
    "Peak Positions List": "Peak positions (e.g., '25.6°, 37.8°, 43.4°')",
    "Identified Phases": "Identified phases (e.g., 'α-Al2O3, β-SiC')",
    "Matching Confidence Scores": "Confidence scores (e.g., '95%, 88%')",
    "Shrinkage Compensation Mechanism": "Mechanism description",
    "Shrinkage Control Strategy Used": "Strategy description",
    "Success Rate of Shrinkage Compensation (%)": "Success rate (e.g., '85')",
    "Applicability to CNC/Formability": "Applicability description",
    "Packaging Stability / Shelf Life": "Stability information",
    "Source Paper": "{file_name}"
    }}
    
    FINAL VALIDATION CHECKLIST:
    ✓ Linear Shrinkage (%) is filled with a numeric value
    ✓ Sintering Temperature (°C) is a precise single temperature  
    ✓ Soaking Time (min or h) is a precise single time
    ✓ Primary Particle Size (µm or nm) is a precise single size
    ✓ Material Name is specific and clear
    ✓ All values are quantitative where possible
    ✓ This represents ONE complete experimental condition
    
    REMEMBER: The goal is to enable correlation analysis between these parameters and shrinkage behavior.
    Focus on the experiment that provides the clearest, most complete dataset for correlation.

    CORRELATION ANALYSIS PRIORITIES:
    1. SHRINKAGE DATA is the most critical - never leave empty if available
    2. TEMPERATURE and TIME must be precise single values for correlation
    3. PARTICLE SIZE should be the primary/average size for correlation
    4. ADDITIVE information must be quantitative (type + amount)
    5. DENSITY values enable shrinkage validation
    6. Choose the experiment with the MOST COMPLETE parameter set
    7. Ensure all values are NUMERIC or clearly convertible to numeric
    8. Focus on experiments where shrinkage is the MAIN MEASUREMENT
    
    CORRELATION EXTRACTION STRATEGY:
    - Look for tables, figures, or results sections with shrinkage data
    - Extract the experimental condition that provides the clearest shrinkage measurement
    - Prioritize experiments with multiple measured parameters
    - If multiple shrinkage values exist, choose the LINEAR SHRINKAGE over volumetric
    """
    
    # Request payload
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.05,  # Lower temperature for more precise extraction
            "topK": 10,
            "topP": 0.7,
            "maxOutputTokens": 8192
        },
        "safetySettings": [
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            }
        ]
    }
    
    try:
        # Minimal delay for speed optimization
        import uuid
        time.sleep(1)  # Minimal 1 second delay for speed
        
        request_id = str(uuid.uuid4())
        headers = {
            "X-Request-ID": request_id,
            "Content-Type": "application/json"
        }
        
        # Make the request
        print(f"Sending request to Gemini Flash API with ID: {request_id}")
        log_message(f"API isteği gönderiliyor (rate limit: 4s gecikme): {file_name}")
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        # Check if request was successful
        if response.status_code == 200:
            result = response.json()
            if "candidates" in result and len(result["candidates"]) > 0:
                response_text = result["candidates"][0]["content"]["parts"][0]["text"]
                print(f"Response received, length: {len(response_text)} characters")
                
                # Extract JSON from response
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                
                if json_start >= 0 and json_end > 0:
                    json_str = response_text[json_start:json_end]
                    try:
                        # JSON string'ini temizle
                        cleaned_json = clean_json_string(json_str)
                        data = json.loads(cleaned_json)
                        data["file_name"] = file_name
                        print(f"Successfully processed: {file_name}")
                        return data
                    except json.JSONDecodeError as e:
                        print(f"JSON parsing error: {e}")
                        print(f"JSON string: {json_str[:200]}...")
                        return None
                else:
                    log_message(f"JSON format not found in response")
                    log_message(f"Response preview: {response_text[:200]}...")
                    return None
        else:
            log_message(f"API error: {response.status_code}")
            log_message(f"Response: {response.text[:200]}...")
            
            # Handle specific quota errors
            if response.status_code == 429:
                log_message("⚠️ Rate limit aşıldı - 30 saniye bekleniyor...")
                time.sleep(30)  # Wait for rate limit reset, then continue fast
            elif response.status_code == 400:
                log_message("⚠️ API isteği hatalı - model veya parametre kontrol edin")
            
            return None
            
    except Exception as e:
        log_message(f"Gemini API error: {e}")
        return None

# Metinde ek shrinkage bilgilerini arama fonksiyonu
def extract_additional_shrinkage_info(text):
    """Metinde shrinkage ile ilgili ek bilgileri arar ve çıkarır"""
    shrinkage_info = {
        "direct_mentions": [],
        "measurement_mentions": [],
        "contextual_mentions": [],
        "technique_mentions": [],
        "regex_matches": []
    }
    
    # Metin yoksa boş sonuç döndür
    if not text:
        return shrinkage_info
    
    # Metni küçük harfe çevir ve satırlara böl
    text_lower = text.lower()
    paragraphs = text.split("\n")
    
    # Doğrudan shrinkage anahtar kelimeleri ara
    for keyword in SHRINKAGE_DIRECT_KEYWORDS:
        if keyword.lower() in text_lower:
            # Anahtar kelimeyi içeren cümleleri bul
            for para in paragraphs:
                if keyword.lower() in para.lower():
                    sentences = re.split(r'(?<=[.!?])\s+', para)
                    for sentence in sentences:
                        if keyword.lower() in sentence.lower():
                            # Cümleyi temizle ve listeye ekle
                            clean_sentence = sentence.strip()
                            if clean_sentence and len(clean_sentence) > 10:
                                shrinkage_info["direct_mentions"].append(clean_sentence)
                            break
    
    # Ölçüm ile ilgili anahtar kelimeleri ara
    for keyword in SHRINKAGE_MEASUREMENT_KEYWORDS:
        if keyword.lower() in text_lower:
            for para in paragraphs:
                if keyword.lower() in para.lower():
                    sentences = re.split(r'(?<=[.!?])\s+', para)
                    for sentence in sentences:
                        if keyword.lower() in sentence.lower():
                            clean_sentence = sentence.strip()
                            if clean_sentence and len(clean_sentence) > 10:
                                shrinkage_info["measurement_mentions"].append(clean_sentence)
                            break
    
    # Bağlamsal anahtar kelimeleri ara
    for keyword in SHRINKAGE_CONTEXTUAL_KEYWORDS:
        if keyword.lower() in text_lower:
            for para in paragraphs:
                if keyword.lower() in para.lower():
                    sentences = re.split(r'(?<=[.!?])\s+', para)
                    for sentence in sentences:
                        if keyword.lower() in sentence.lower():
                            clean_sentence = sentence.strip()
                            if clean_sentence and len(clean_sentence) > 10:
                                shrinkage_info["contextual_mentions"].append(clean_sentence)
                            break
    
    # Teknik anahtar kelimeleri ara
    for keyword in SHRINKAGE_ADDITIVES_TECHNIQUES:
        if keyword.lower() in text_lower:
            for para in paragraphs:
                if keyword.lower() in para.lower():
                    sentences = re.split(r'(?<=[.!?])\s+', para)
                    for sentence in sentences:
                        if keyword.lower() in sentence.lower():
                            clean_sentence = sentence.strip()
                            if clean_sentence and len(clean_sentence) > 10:
                                shrinkage_info["technique_mentions"].append(clean_sentence)
                            break
    
    # Regex kalıplarını ara
    for pattern in SHRINKAGE_REGEX_PATTERNS:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            # Eşleşen cümleyi bul
            start_pos = max(0, match.start() - 100)
            end_pos = min(len(text), match.end() + 100)
            context = text[start_pos:end_pos]
            
            # Cümleyi ayır
            sentences = re.split(r'(?<=[.!?])\s+', context)
            for sentence in sentences:
                if match.group(0).lower() in sentence.lower():
                    clean_sentence = sentence.strip()
                    if clean_sentence and len(clean_sentence) > 10:
                        shrinkage_info["regex_matches"].append(clean_sentence)
                    break
    
    # Tekrarlanan cümleleri kaldır
    for key in shrinkage_info:
        shrinkage_info[key] = list(set(shrinkage_info[key]))
    
    return shrinkage_info

# Sonuçları JSON olarak kademeli kaydetme fonksiyonu
def save_partial_results(results, batch_size=50):
    """Sonuçları belirli sayıda gruplar halinde kaydet"""
    if not results or len(results) == 0:
        return
    
    json_folder = os.path.join(OUTPUT_FOLDER, "json")
    os.makedirs(json_folder, exist_ok=True)
    
    # Son grup numarasını hesapla
    batch_num = (len(results) - 1) // batch_size + 1
    
    try:
        # Eğer sonuç sayısı batch_size'ın tam katıysa, kısmi sonuçları kaydet
        if len(results) % batch_size == 0:
            partial_path = os.path.join(json_folder, f"partial_results_batch_{batch_num}.json")
            with open(partial_path, "w", encoding="utf-8") as f:
                json.dump(results[-batch_size:], f, ensure_ascii=False, indent=2)
            log_message(f"Kısmi sonuçlar kaydedildi (Batch {batch_num}): {partial_path}")
            
            # JSONL formatını da güncelle
            jsonl_path = os.path.join(json_folder, "fine_tuning_data.jsonl")
            with open(jsonl_path, "w" if batch_num == 1 else "a", encoding="utf-8") as f:
                for item in results[-batch_size:]:
                    # Fine-tuning için uygun format
                    training_example = {
                        "messages": [
                            {"role": "system", "content": "You are a specialized ceramics data extraction system focused particularly on identifying shrinkage-related information."},
                            {"role": "user", "content": f"Extract key information about shrinkage control from this ceramic research paper titled: \"{item.get('title', '')}\". Focus on materials, shrinkage methods, additives, and measured values."},
                            {"role": "assistant", "content": json.dumps(item, ensure_ascii=False)}
                        ]
                    }
                    f.write(json.dumps(training_example, ensure_ascii=False) + "\n")
        
        # Her 2 gruptan sonra (her 100 dosyada bir), tüm sonuçları tek dosyaya kaydet
        if len(results) % (batch_size * 2) == 0:
            all_results_path = os.path.join(json_folder, "all_results_so_far.json")
            with open(all_results_path, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            log_message(f"Şu ana kadarki tüm sonuçlar kaydedildi: {all_results_path}")
            
    except Exception as e:
        log_message(f"Kısmi sonuçlar kaydedilirken hata: {e}")
        log_message(traceback.format_exc())
        
        # Hata verileri kaydet
        error_path = os.path.join(json_folder, f"error_data_batch_{batch_num}.txt")
        with open(error_path, "w", encoding="utf-8") as f:
            f.write(f"Hata: {e}\n")
            f.write(f"Sonuç sayısı: {len(results)}\n")
            f.write(traceback.format_exc())

# Ana fonksiyon
def main():
    # Log dosyasını başlat
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"İşlem başlatıldı: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # API anahtarını kontrol et
    if not GOOGLE_API_KEY:
        log_message("HATA: API anahtarı bulunamadı. .env dosyasını kontrol edin.")
        return
    
    log_message("Makale işleme başlatılıyor...")
    
    # Önce vektör veritabanını sıfırla
    reset_vectorstore()
    log_message(f"Ana vektör veritabanı sıfırlandı: {VECTORSTORE_PATH}")
    
    try:
        # Google Drive'a bağlan
        log_message("Google Drive'a bağlanılıyor...")
        drive_service = get_drive_service()
        
        # Klasördeki dosyaları al
        log_message(f"Klasör ID: {FOLDER_ID} içindeki dosyalar listeleniyor...")
        files = get_files_from_folder(drive_service, FOLDER_ID)
        
        if not files:
            log_message('Klasörde dosya bulunamadı.')
            return
        
        log_message(f"Toplam {len(files)} dosya bulundu.")
        
        # JSON çıktı klasörünü oluştur
        json_folder = os.path.join(OUTPUT_FOLDER, "json")
        os.makedirs(json_folder, exist_ok=True)
        
        # Önceki JSONL dosyasını temizle
        jsonl_path = os.path.join(json_folder, "fine_tuning_data.jsonl")
        with open(jsonl_path, "w", encoding="utf-8") as f:
            f.write("")  # Dosyayı boşalt
        
        results = []
        count = 0
        success_count = 0
        error_count = 0
        
        # Her dosyayı işle
        for file in files:
            count += 1
            file_id = file['id']
            file_name = file['name']
            mime_type = file['mimeType']
            
            log_message(f"İşleniyor: {count}/{len(files)} - {file_name}")

            # Vektör veritabanını her makale için sıfırlamaya gerek yok
            # Tüm makaleler aynı veritabanına eklenecek

            # Sadece PDF dosyalarını işle
            if mime_type == 'application/pdf':
                try:
                    log_message(f"Dosya indiriliyor: {file_name}")
                    # Dosyayı indir
                    request = drive_service.files().get_media(fileId=file_id)
                    file_content = io.BytesIO()
                    downloader = MediaIoBaseDownload(file_content, request)
                    
                    done = False
                    while not done:
                        status, done = downloader.next_chunk()
                        log_message(f"İndirme ilerlemesi: %{int(status.progress() * 100)}")
                    
                    # PDF'yi metne dönüştür
                    file_content.seek(0)
                    log_message(f"Metne dönüştürülüyor: {file_name}")
                    # PDF → metin
                    text = extract_text_from_pdf(file_content)

                    # → RAG pipeline'a hemen ingest et
                    doc = Document(page_content=text, metadata={"source": file_name})
                    ingest_documents([doc])
                    log_message(f"✅ Vectorstore güncellendi: {file_name}")

                    # 1) Ek shrinkage cümlelerini çıkar
                    additional_info = extract_additional_shrinkage_info(text)
                    log_message(f"Ek shrinkage bilgileri bulundu: {sum(len(v) for v in additional_info.values())} adet cümle")

                    # 2) RAG ile ilgili parçaları çek
                    context = get_context_for_queries(RAG_QUERIES, k=5)
                    log_message(f"RAG context uzunluğu: {len(context)} karakter")

                    # 3) **RE-ENABLED: Extract data from images/graphs with Cloud credits**
                    file_content.seek(0)  # Reset for vision processing
                    log_message(f"🔍 Vision analysis başlatılıyor (Cloud credits): {file_name}")
                    vision_data = process_pdf_with_vision(file_content, text, file_name)
                    log_message(f"Vision analizi tamamlandı: {len(vision_data)} görsel öğe analiz edildi")

                    # 4) Gemini'ye context'i gönder ve multiple extraction yap
                    result = process_article_with_gemini(context, file_name)
                    
                    # 5) Eğer tek bir sonuç varsa, onu çoklu satırlara böl
                    if result:
                        # Çoklu değer içeren alanları kontrol et ve böl
                        expanded_results = expand_single_result_to_multiple_rows(result)
                        
                        # Her expanded result için ayrı işlem yap
                        for expanded_result in expanded_results:
                            # Vision data'yı merge et
                            if vision_data:
                                expanded_result = merge_text_and_vision_data(expanded_result, vision_data)
                            
                            # Sonuç listesine ekle
                            results.append(expanded_result)
                        
                        success_count += 1
                        log_message(f"Başarıyla işlendi ({len(expanded_results)} satır): {file_name}")
                    else:
                        log_message(f"İşleme başarısız: {file_name}")
                        error_count += 1
                        
                    # Orijinal tek sonuç işleme kodu kaldırıldı
                        
                        # Her 50 dosyada bir kademeli kaydet
                        if success_count % 50 == 0:
                            save_partial_results(results, 50)
                        
                except Exception as e:
                    log_message(f"Dosya işleme hatası ({file_name}): {e}")
                    error_count += 1
                    
                    # Hata detaylarını kaydet
                    error_folder = os.path.join(OUTPUT_FOLDER, "errors")
                    os.makedirs(error_folder, exist_ok=True)
                    error_file_path = os.path.join(error_folder, f"error_{file_name}.txt")
                    with open(error_file_path, "w", encoding="utf-8") as f:
                        f.write(f"Hata: {e}\n")
                        f.write(traceback.format_exc())
                        
            else:
                log_message(f"PDF olmayan dosya atlanıyor: {file_name}")
        
        log_message(f"İşleme tamamlandı: {success_count} başarılı, {error_count} başarısız, toplam {count} dosya")
        
        # Sonuçları Excel'e kaydet
        if results:
            # Sonuçları Excel'e kaydet
    
            log_message("Excel raporu oluşturuluyor...")
            df_data = []
            
            try:
                for item in results:
                    log_message(f"Excel'e ekleniyor: {item.get('file_name', '')}")
                    
                    # Use exact Excel column names from the new schema
                    row_data = {}
                    
                    # Copy all fields from the new schema
                    excel_columns = [
                        'Material Name', 'Primary Phase Composition', 'Secondary Phases', 
                        'Sintering Additive Type', 'Sintering Additive Amount (%)', 'Metal Content',
                        'Primary Particle Size (µm or nm)', 'Particle Size Distribution (D10, D50, D90)', 
                        'Particle Morphology', 'Multimodal Distribution Type', 'Sintering Temperature (°C)',
                        'Heating Rate (°C/min)', 'Soaking Time (min or h)', 'Cooling Rate (°C/min)',
                        'Sintering Atmosphere', 'Sintering Profile Type', 'Binder Type and Concentration',
                        'Forming Method', 'Green Density (%)', 'Green Strength (Pa)', 
                        'Homogenization Time/Method', 'Linear Shrinkage (%)', 'Volumetric Shrinkage (%)',
                        'Initial Density (%)', 'Final Sintered Density (%)', 'Final Porosity (%)',
                        'Grain Size (µm or nm)', 'Flexural Strength (MPa)', 'Compressive Strength (MPa)',
                        'Hardness', 'Fracture Toughness', 'Phase_1_Name', 'Phase_1_Amount (%)',
                        'Phase_2_Name', 'Phase_2_Amount (%)', 'Number of Phases Identified',
                        'Crystallinity (%)', 'Amorphous Content (%)', '2θ Values', 'Intensity Values',
                        'Peak Positions List', 'Identified Phases', 'Matching Confidence Scores',
                        'Shrinkage Compensation Mechanism', 'Shrinkage Control Strategy Used',
                        'Success Rate of Shrinkage Compensation (%)', 'Applicability to CNC/Formability',
                        'Packaging Stability / Shelf Life', 'Source Paper'
                    ]
                    
                    # Map each Excel column to the item data with proper flattening
                    for col in excel_columns:
                        value = item.get(col, "")
                        
                        # Handle different data types properly
                        if isinstance(value, list):
                            # Convert list to string, filter out None/empty values
                            clean_list = [str(v) for v in value if v and str(v).strip()]
                            row_data[col] = safe_join(clean_list) if clean_list else ""
                        elif isinstance(value, dict):
                            # Convert dict to readable string format
                            if value:
                                dict_parts = []
                                for k, v in value.items():
                                    if v is not None:
                                        if isinstance(v, list):
                                            v_str = safe_join([str(x) for x in v if x is not None])
                                        else:
                                            v_str = str(v)
                                        dict_parts.append(f"{k}: {v_str}")
                                row_data[col] = "; ".join(dict_parts) if dict_parts else ""
                            else:
                                row_data[col] = ""
                        elif value is None or value == "null":
                            row_data[col] = ""
                        else:
                            # Simple string/number values
                            row_data[col] = str(value).strip() if value else ""
                    
                    df_data.append(row_data)
                
                # DataFrame oluştur
                df = pd.DataFrame(df_data)
                
                # 1. Excel dosyalarını kaydet
                log_message("Excel dosyaları kaydediliyor...")
                
                # Ana analiz dosyası
                excel_path = os.path.join(OUTPUT_FOLDER, "article_analysis.xlsx")
                df.to_excel(excel_path, index=False)
                log_message(f"Ana Excel dosyası kaydedildi: {excel_path}")
                
                # Tüm sonuçlar Excel dosyası (all_results.xlsx)
                all_results_excel_path = os.path.join(OUTPUT_FOLDER, "all_results.xlsx")
                df.to_excel(all_results_excel_path, index=False)
                log_message(f"Tüm sonuçlar Excel dosyası kaydedildi: {all_results_excel_path}")
                
                # 2. Son JSON dosyalarını kaydet
                try:
                    log_message("Nihai JSON dosyaları kaydediliyor...")
                    
                    # Tekrarlanan dosyaları temizle
                    log_message("Tekrarlanan sonuçlar temizleniyor...")
                    unique_results = []
                    seen_files = set()
                    
                    for item in results:
                        file_name = item.get("file_name", "")
                        if file_name and file_name not in seen_files:
                            seen_files.add(file_name)
                            unique_results.append(item)
                    
                    log_message(f"Tekrarlar temizlendi: {len(results)} -> {len(unique_results)} benzersiz sonuç")
                    
                    # Tüm sonuçları tek JSON dosyasında topla
                    final_json_path = os.path.join(json_folder, "all_results.json")
                    with open(final_json_path, "w", encoding="utf-8") as f:
                        json.dump(unique_results, f, ensure_ascii=False, indent=2)
                    log_message(f"Tüm sonuçlar JSON olarak kaydedildi: {final_json_path}")
                    
                    # Fine-tuning için özel JSONL formatı
                    ft_jsonl_path = os.path.join(json_folder, "fine_tuning_data_clean.jsonl")
                    with open(ft_jsonl_path, "w", encoding="utf-8") as f:
                        for item in unique_results:
                            # Fine-tuning için uygun format
                            training_example = {
                                "messages": [
                                    {"role": "system", "content": "You are a specialized ceramics data extraction system focused particularly on identifying shrinkage-related information."},
                                    {"role": "user", "content": f"Extract key information about shrinkage control from this ceramic research paper titled: \"{item.get('title', '')}\". Focus on materials, shrinkage methods, additives, and measured values."},
                                    {"role": "assistant", "content": json.dumps(item, ensure_ascii=False)}
                                ]
                            }
                            f.write(json.dumps(training_example, ensure_ascii=False) + "\n")
                    log_message(f"Fine-tuning verisi kaydedildi: {ft_jsonl_path}")
                    
                    # Sonuçları güncelle
                    results = unique_results
                    
                except Exception as e:
                    log_message(f"JSON kaydetme hatası: {e}")
                    log_message(traceback.format_exc())
                    
                    # Hata durumunda birkaç dosyaya bölerek kaydet
                    chunk_size = 20
                    for i in range(0, len(results), chunk_size):
                        chunk = results[i:i+chunk_size]
                        chunk_path = os.path.join(json_folder, f"results_chunk_{i//chunk_size+1}.json")
                        with open(chunk_path, "w", encoding="utf-8") as f:
                            json.dump(chunk, f, ensure_ascii=False, indent=2)
                        log_message(f"Sonuç parçası kaydedildi: {chunk_path}")
                
                # Shrinkage bilgilerini ayrı bir Excel'e kaydet
                log_message("Shrinkage detay Excel'i hazırlanıyor...")
                shrinkage_data = []
                for item in results:
                    file_name = item.get("file_name", "")
                    title = item.get("title", "")
                    
                    # Shrinkage kontrol bilgileri
                    shrinkage_control = item.get("shrinkage_control", {})
                    methods = shrinkage_control.get("methods", []) if isinstance(shrinkage_control.get("methods"), list) else []
                    additives = shrinkage_control.get("additives", []) if isinstance(shrinkage_control.get("additives"), list) else []
                    measured_shrinkage = shrinkage_control.get("measured_shrinkage", "")
                    comparison = shrinkage_control.get("comparison", "")
                    
                    # Ek shrinkage bilgileri
                    additional_info = item.get("additional_shrinkage_info", {})
                    direct_mentions = additional_info.get("direct_mentions", [])
                    measurement_mentions = additional_info.get("measurement_mentions", [])
                    contextual_mentions = additional_info.get("contextual_mentions", [])
                    technique_mentions = additional_info.get("technique_mentions", [])
                    regex_matches = additional_info.get("regex_matches", [])
                    
                    # Her bir shrinkage bilgisi için bir satır ekle
                    # Ana shrinkage bilgileri
                    for method in methods:
                        if method:
                            shrinkage_data.append({
                                "file_name": file_name,
                                "title": title,
                                "type": "direct_method",
                                "content": method
                            })
                    
                    for additive in additives:
                        if additive:
                            shrinkage_data.append({
                                "file_name": file_name,
                                "title": title,
                                "type": "additive",
                                "content": additive
                            })
                    
                    if measured_shrinkage:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "measured_value",
                            "content": measured_shrinkage
                        })
                    
                    if comparison:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "comparison",
                            "content": comparison
                        })
                    
                    # Ek shrinkage bilgileri
                    for mention in direct_mentions:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "direct_mention",
                            "content": mention
                        })
                    
                    for mention in measurement_mentions:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "measurement_mention",
                            "content": mention
                        })
                    
                    for mention in contextual_mentions:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "contextual_mention",
                            "content": mention
                        })
                    
                    for mention in technique_mentions:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "technique_mention",
                            "content": mention
                        })
                    
                    for match in regex_matches:
                        shrinkage_data.append({
                            "file_name": file_name,
                            "title": title,
                            "type": "regex_match",
                            "content": match
                        })
                
                # Shrinkage bilgilerini Excel'e kaydet
                if shrinkage_data:
                    shrinkage_df = pd.DataFrame(shrinkage_data)
                    shrinkage_excel_path = os.path.join(OUTPUT_FOLDER, "shrinkage_details.xlsx")
                    shrinkage_df.to_excel(shrinkage_excel_path, index=False)
                    log_message(f"Shrinkage detayları kaydedildi: {shrinkage_excel_path}")
                
                # İlk birkaç satırı göster
                log_message("\nExcel önizlemesi (ilk 3 satır):")
                log_message(str(df.head(3)))
                
            except Exception as e:
                log_message(f"Excel oluşturulurken hata: {e}")
                log_message(traceback.format_exc())
                
                # Kritik veriler CSV olarak kurtarılmaya çalışılır
                try:
                    backup_path = os.path.join(OUTPUT_FOLDER, "backup_data.csv")
                    if df_data:
                        pd.DataFrame(df_data).to_csv(backup_path, index=False)
                        log_message(f"Yedek veri CSV olarak kaydedildi: {backup_path}")
                except:
                    log_message("Yedek CSV de oluşturulamadı.")
        else:
            log_message("İşlenecek makale bulunamadı.")
    
    except Exception as e:
        log_message(f"Genel hata: {e}")
        log_message(traceback.format_exc())
    
    finally:
        # İşlem bittiğinde özet rapor
        log_message("\n------ İŞLEM ÖZET RAPORU ------")
        log_message(f"Toplam dosya sayısı: {count}")
        log_message(f"Başarıyla işlenen dosya sayısı: {success_count}")
        log_message(f"Hatalı dosya sayısı: {error_count}")
        
        # Çıktı dosyalarını listele
        log_message("\n📁 OLUŞTURULAN DOSYALAR:")
        output_files = [
            "Output/article_analysis.xlsx",
            "Output/all_results.xlsx", 
            "Output/json/all_results.json",
            "Output/json/fine_tuning_data_clean.jsonl",
            "Output/shrinkage_details.xlsx",
            "Output/process_log.txt"
        ]
        
        for file_path in output_files:
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                log_message(f"  ✅ {file_path} ({file_size:,} bytes)")
            else:
                log_message(f"  ❌ {file_path} (oluşturulmadı)")
        
        log_message(f"\n🎉 İşlem sona erdi: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        log_message("✅ Vision işleme aktif (Google Cloud credits)")
        log_message("✅ RAG entegrasyonu aktif - gelişmiş metin çıkarımı")
        log_message("✅ Graf/resim analizi aktif - maksimum veri çıkarımı")

if __name__ == "__main__":
    main()