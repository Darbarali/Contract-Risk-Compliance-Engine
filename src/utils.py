import io
import PyPDF2
import docx
import json
import datetime
import os

def log_audit_trail(filename, contract_type, risk_score):
    """Logs the analysis event to a local JSON file for audit."""
    audit_file = "audit_log.json"
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "filename": filename,
        "contract_type": contract_type,
        "risk_score": risk_score
    }
    
    data = []
    if os.path.exists(audit_file):
        try:
            with open(audit_file, "r") as f:
                data = json.load(f)
        except:
            pass
            
    data.append(entry)
    
    with open(audit_file, "w") as f:
        json.dump(data, f, indent=4)


def extract_text_from_pdf(file_bytes):
    """Extracts text from a PDF file."""
    try:
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    except Exception as e:
        return f"Error extracting PDF text: {str(e)}"

def extract_text_from_docx(file_bytes):
    """Extracts text from a DOCX file."""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        return f"Error extracting DOCX text: {str(e)}"

def extract_text_from_file(uploaded_file):
    """Dispatcher for extracting text based on file type."""
    if uploaded_file is None:
        return ""
    
    file_type = uploaded_file.type
    
    if "pdf" in file_type:
        return extract_text_from_pdf(uploaded_file.getvalue())
    elif "word" in file_type or "officedocument" in file_type:
        return extract_text_from_docx(uploaded_file.getvalue())
    elif "text" in file_type:
        return str(uploaded_file.getvalue(), "utf-8")
    else:
        return "Unsupported file format."
