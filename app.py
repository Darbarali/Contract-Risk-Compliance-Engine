import streamlit as st
import pandas as pd
from src.utils import extract_text_from_file, log_audit_trail
from src.nlp import get_processor
from src.llm import LLMEngine
import time

# Page Config
st.set_page_config(
    page_title="LegalEagle AI - Contract Risk Engine",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Session State for API Key & Provider
if 'api_key' not in st.session_state:
    # Check secrets for keys
    if "GEMINI_API_KEY" in st.secrets:
        st.session_state['api_key'] = st.secrets["GEMINI_API_KEY"]
        st.session_state['provider'] = "gemini"
    else:
        st.session_state['api_key'] = ""
        st.session_state['provider'] = "openai"

if 'provider' not in st.session_state:
    st.session_state['provider'] = "openai"

# Sidebar
with st.sidebar:
    st.title("⚖️ LegalEagle AI")
    st.markdown("### Intelligent Contract Analysis for SMEs")
    
    menu = st.radio("Navigation", ["Dashboard", "Analyze Contract", "Templates", "Settings"])
    
    st.markdown("---")
    st.markdown("### System Status")
    if st.session_state['api_key']:
        st.success(f"Connected ({st.session_state['provider'].capitalize()})")
    else:
        st.warning("No API Key")
    
    with st.expander("About"):
        st.write("An advanced GenAI legal assistant for identifying risks in business contracts.")

# --- UTILS FOR UI ---
def display_risk_score(score, level):
    color = "#00c853" if level == "Low" else "#ffa400" if level == "Medium" else "#ff4b4b"
    st.markdown(
        f"""
        <div style="text-align: center; padding: 20px; border-radius: 10px; background-color: #161b22; border: 1px solid #30363d;">
            <h2 style="margin:0; color: #c9d1d9;">Overall Risk Score</h2>
            <h1 style="font-size: 4rem; margin:0; color: {color};">{score}/100</h1>
            <h3 style="color: {color}; margin-top: -10px;">{level.upper()} RISK</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_clause_card(clause):
    risk_class = f"risk-card-{clause['risk_level'].lower()}"
    with st.container():
        st.markdown(f"""
        <div class="clause-box {risk_class}">
            <h4 style="margin-top:0;">{clause['title']} <span style="font-size:0.8em; opacity:0.8">({clause['risk_level']} Risk)</span></h4>
            <p><strong>Explanation:</strong> {clause['explanation']}</p>
            {f"<p style='color: #ffbdbd;'><strong>⚠️ Issue:</strong> {clause['issue']}</p>" if clause.get('issue') else ""}
            {f"<p style='color: #b9f6ca;'><strong>💡 Recommendation:</strong> {clause['recommendation']}</p>" if clause.get('recommendation') else ""}
        </div>
        """, unsafe_allow_html=True)

# --- PAGES ---

if menu == "Settings":
    st.header("⚙️ Settings")
    st.markdown("Configure your AI Engine parameters.")
    
    # Provider Selection
    provider_option = st.selectbox("AI Provider", ["OpenAI", "Gemini"], index=0 if st.session_state['provider'] == "openai" else 1)
    if provider_option.lower() != st.session_state['provider']:
        st.session_state['provider'] = provider_option.lower()
        st.rerun()

    api_key_input = st.text_input(f"{provider_option} API Key", value=st.session_state['api_key'], type="password")
    
    if api_key_input:
        st.session_state['api_key'] = api_key_input
        if api_key_input != st.session_state.get('last_key', ''):
             st.success("API Key updated.")
             st.session_state['last_key'] = api_key_input
    else:
        st.warning(f"Please enter a {provider_option} API Key to enable live AI analysis.")

    st.subheader("Model Configuration")
    if st.session_state['provider'] == "openai":
        st.selectbox("Model", ["GPT-4 Turbo", "GPT-3.5 Turbo"])
    else:
        st.selectbox("Model", ["Gemini 1.5 Flash", "Gemini 1.5 Pro"]) 

elif menu == "Dashboard":
    st.title("Welcome to LegalEagle AI")
    st.markdown("""
    ### Empowers SMEs to negotiate better contracts.
    
    Upload your contract to get started with:
    - **Risk Scoring**: Instant evaluation of contract safety.
    - **Plain Language Summaries**: Understand complex legalese.
    - **Clause Analysis**: Spot hidden traps like automatic renewals or unfair indemnities.
    """)
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Contracts Analyzed", "12")
    with c2:
        st.metric("High Risk Detected", "3")
    with c3:
        st.metric("Savings Potential", "₹ 4.5L")

    st.markdown("### Recent Activity")
    st.dataframe(pd.DataFrame({
        "Contract Name": ["Vendor_Agreement_v2.pdf", "Employment_Offer.docx", "Office_Lease.pdf"],
        "Date": ["2023-10-24", "2023-10-22", "2023-10-20"],
        "Risk": ["Medium", "Low", "High"],
        "Status": ["Reviewed", "Pending", "Action Required"]
    }), use_container_width=True)

elif menu == "Analyze Contract":
    st.header("📄 Analyze Contract")
    
    uploaded_file = st.file_uploader("Upload Contract (PDF, DOCX, TXT)", type=['pdf', 'docx', 'txt'])
    
    if uploaded_file:
        start_process = st.button("Analyze Document")
        
        if start_process:
            with st.spinner("Extracting text..."):
                text = extract_text_from_file(uploaded_file)
            
            if not text:
                st.error("Could not extract text. Please try another file.")
            else:
                with st.spinner("AI Processing in progress... (This may take a moment)"):
                    # Initialize Engines
                    nlp = get_processor()
                    llm = LLMEngine(api_key=st.session_state['api_key'], provider=st.session_state.get('provider', 'openai'))
                    
                    # Run Analysis
                    analysis = llm.analyze_contract(text)
                    
                    # Entities (Client-side NLP for speed/display)
                    entities = nlp.extract_entities(text)
                
                # --- RESULTS VIEW ---
                st.success("Analysis Complete!")
                
                # Audit Log
                log_audit_trail(uploaded_file.name, analysis.get("contract_type", "Unknown"), analysis.get("overall_risk_score", 0))

                # Report Generation
                def create_pdf_report(analysis_data):
                    from fpdf import FPDF
                    pdf = FPDF()
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 16)
                    pdf.cell(0, 10, f"Legal Risk Report: {analysis_data.get('contract_type', 'Contract')}", ln=True, align='C')
                    
                    pdf.set_font("Arial", "", 12)
                    pdf.ln(10)
                    pdf.cell(0, 10, f"Overall Risk Score: {analysis_data.get('overall_risk_score')}/100 ({analysis_data.get('risk_level')})", ln=True)
                    
                    pdf.ln(5)
                    pdf.set_font("Arial", "B", 14)
                    pdf.cell(0, 10, "Executive Summary", ln=True)
                    pdf.set_font("Arial", "", 12)
                    pdf.multi_cell(0, 10, analysis_data.get("summary", ""))
                    
                    pdf.ln(5)
                    pdf.set_font("Arial", "B", 14)
                    pdf.cell(0, 10, "High Risk Clauses", ln=True)
                    pdf.set_font("Arial", "", 12)
                    
                    for clause in analysis_data.get("clauses", []):
                        if clause['risk_level'] == 'High':
                            pdf.set_font("Arial", "B", 12)
                            pdf.cell(0, 10, f"- {clause['title']}", ln=True)
                            pdf.set_font("Arial", "", 11)
                            pdf.multi_cell(0, 8, f"Issue: {clause.get('issue', 'N/A')}")
                            pdf.multi_cell(0, 8, f"Recommendation: {clause.get('recommendation', 'N/A')}")
                            pdf.ln(2)
                            
                    return pdf.output(dest='S').encode('latin-1')

                # Top Section: Update Layout to include Download
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.subheader(analysis.get("contract_type", "Unknown Contract"))
                    st.markdown(f"**Parties**: {', '.join(analysis.get('parties', []))}")
                    st.markdown("### Executive Summary")
                    st.info(analysis.get("summary", "No summary available."))
                    
                    # PDF Download
                    try:
                        pdf_bytes = create_pdf_report(analysis)
                        st.download_button("📩 Download PDF Report", data=pdf_bytes, file_name="Legal_Risk_Report.pdf", mime="application/pdf")
                    except Exception as e:
                        st.error(f"Could not generate PDF: {e}")

                    with st.expander("Extracted Entities (Auto-detected)"):
                        st.json(entities)

                with col2:
                    display_risk_score(analysis.get("overall_risk_score", 0), analysis.get("risk_level", "Unknown"))
                
                # Compliance Section
                st.subheader("🛡️ Compliance & Issues")
                comp = analysis.get("compliance_check", {})
                c_col1, c_col2 = st.columns(2)
                with c_col1:
                    st.markdown("**Jurisdiction Check**")
                    st.write(comp.get("jurisdiction_issues", "N/A"))
                with c_col2:
                    st.markdown("**Indian Law Compliance**")
                    st.write(comp.get("indian_law_compliance", "N/A"))

                # Clauses Section
                st.markdown("---")
                st.subheader("🔍 Clause-by-Clause Analysis")
                
                tab1, tab2, tab3 = st.tabs(["All Clauses", "High Risk Only", "Missing Clauses"])
                
                clauses = analysis.get("clauses", [])
                
                with tab1:
                    for clause in clauses:
                        render_clause_card(clause)
                        
                with tab2:
                    high_risks = [c for c in clauses if c['risk_level'] == 'High']
                    if not high_risks:
                        st.success("No High Risk clauses detected.")
                    else:
                        for clause in high_risks:
                            render_clause_card(clause)
                            
                with tab3:
                    missing = analysis.get("missing_clauses", [])
                    if missing:
                        st.warning(f"The following standard clauses appear to be missing: {', '.join(missing)}")
                        st.markdown("Consider requesting these to be added for your protection.")
                    else:
                        st.success("No critical clauses appear to be missing.")

elif menu == "Templates":
    st.header("📝 Contract Templates")
    st.markdown("Download standard, SME-friendly templates customized for Indian jurisdiction.")
    
    template_type = st.selectbox("Select Template Type", ["NDA (Non-Disclosure Agreement)", "Employment Offer Letter", "Service Agreement", "Vendor Contract"])
    
    col1, col2 = st.columns(2)
    with col1:
        party_a = st.text_input("Party A Name (e.g. Company)")
    with col2:
        party_b = st.text_input("Party B Name (e.g. Employee/Vendor)")
        
    if st.button("Generate Template"):
        with st.spinner("Drafting..."):
            time.sleep(1) # Visual effect
            st.markdown(f"### {template_type}")
            st.markdown(f"**Between**: {party_a} **and** {party_b}")
            st.text_area("Draft Preview", value=f"This AGREEMENT is made on [Date] between {party_a} and {party_b}...\n(Full template content would be generated by LLM here)", height=300)
            
            st.download_button("Download .docx", data="Mock binary data", file_name=f"{template_type.replace(' ', '_')}.docx")

