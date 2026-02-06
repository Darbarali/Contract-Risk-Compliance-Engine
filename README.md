# LegalEagle AI - Contract Risk & Compliance Engine

A sophisticated GenAI-powered legal assistant for Indian SMEs.

## Features
- **Contract Analysis**: Extracts clauses, identifies risks, and scores contracts.
- **Multilingual Support**: Handles English and Hindi contracts (via LLM).
- **Risk Visualization**: Clear indication of High/Medium/Low risk clauses.
- **Templates**: Generate standard legal templates.

## Setup
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. (Optional) Install Spacy model for better entity detection:
   ```
   python -m spacy download en_core_web_sm
   ```

## Running the App
Double click `run_app.bat` or run:
```
streamlit run app.py
```

## API Keys
To use the full power of the AI, enter your OpenAI API Key in the 'Settings' tab.
Without a key, the system runs in **Mock Mode** for demonstration.
