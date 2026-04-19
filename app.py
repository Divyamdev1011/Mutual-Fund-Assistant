import streamlit as st
from pdf_reader import load_local_pdfs, load_url_sources
from preprocess import build_chunks
from search import is_refusal_query, build_search_index, top_match, format_answer, normalize_query

DATA_FOLDER = "data"

# Add your URL links here - the app will fetch data from these URLs
URL_SOURCES = [
    # SEBI pages (good content)
    "https://investor.sebi.gov.in/elss.html",
    "https://investor.sebi.gov.in/exit_load.html",
    "https://investor.sebi.gov.in/riskometer.html",

    # Better AMFI pages (try different endpoints)
    "https://www.amfiindia.com/investor-corner/knowledge-center/expense-ratio",
    "https://www.amfiindia.com/investor-corner/knowledge-center/myths-and-facts",

    # Other useful mutual fund resources
    "https://www.mutualfundssahihai.com/en/what-is-expense-ratio",
    "https://www.mutualfundssahihai.com/en/what-is-exit-load",
    "https://www.mutualfundssahihai.com/en/elss-tax-saver-mutual-funds",
]

EXAMPLE_QUESTIONS = [
    "What is expense ratio of SBI Bluechip Fund?",
    "What is exit load?",
    "What is ELSS lock-in?",
]


def load_sources():
    """Load and preprocess documents from local PDFs and optional URLs."""
    local_sources = load_local_pdfs(DATA_FOLDER)
    url_sources = load_url_sources(URL_SOURCES)
    return local_sources + url_sources


@st.cache_data(show_spinner=False)
def load_index():
    sources = load_sources()
    chunked_sources = build_chunks(sources)
    return build_search_index(chunked_sources)


def get_source_label(source: str) -> str:
    if source and source.startswith("http"):
        return f"[{source}]({source})"
    return source or "Official mutual fund documentation"


def render_message(message: dict):
    if message["role"] == "user":
        st.markdown(
            f'<div class="chat-bubble user"><span class="message-icon">👤</span>{message["content"]}</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="chat-bubble assistant"><span class="message-icon">🤖</span>{message["content"]}</div>',
            unsafe_allow_html=True,
        )
        if message.get("source"):
            source_label = get_source_label(message["source"])
            st.markdown(
                f"""
                <div style="
                margin-top: 8px;
                background: #f9fafb;
                border: 1px solid #D1D5DB;
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 13px;
                color: #6B7280;
            ">
                Source: {source_label}
                </div>
                """,
                unsafe_allow_html=True,
            )


def process_prompt(prompt: str):
    normalized_prompt = normalize_query(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    if is_refusal_query(prompt):
        response = (
            "I can only provide factual information about mutual funds. "
            "For investment decisions, please refer to official sources like AMFI (https://www.amfiindia.com/) or SEBI (https://www.sebi.gov.in/)."
        )
        st.session_state.messages.append({"role": "assistant", "content": response})
        return

    match = top_match(normalized_prompt, st.session_state.index)
    if match and match.get("chunk"):
        response = format_answer(match["chunk"])
        source = match["chunk"].get("source", "Official mutual fund documentation")
    else:
        fallback_match = top_match(normalized_prompt, st.session_state.index)
        if fallback_match and fallback_match.get("chunk"):
            response = (
                "I couldn't find an exact match, but here's relevant information:\n"
                f"{format_answer(fallback_match['chunk'])}"
            )
            source = fallback_match["chunk"].get("source", "Official mutual fund documentation")
        else:
            response = (
                "I couldn't find specific information about that topic. "
                "Please check official documents from AMFI (https://www.amfiindia.com/) or SEBI (https://www.sebi.gov.in/) for the most current information."
            )
            source = None

    assistant_message = {"role": "assistant", "content": response}
    if source:
        assistant_message["source"] = source
    st.session_state.messages.append(assistant_message)


def main():
    # Initialize session state for conversation history FIRST
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "index" not in st.session_state:
        st.session_state.index = None

    # Custom CSS for Groww-inspired fintech aesthetic
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Force full page light background */
    html, body, [data-testid="stAppViewContainer"] {
        background-color: #F9FAFB !important;
    }

    /* Simple chat bubble styling */
    .chat-bubble {
        padding: 16px 20px !important;
        border-radius: 20px !important;
        margin-bottom: 12px !important;
        line-height: 1.6 !important;
        word-break: break-word !important;
        white-space: pre-wrap !important;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08) !important;
    }

    .chat-bubble.user {
        background: #ffffff !important;
        color: #111827 !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        max-width: 75% !important;
        border: 1px solid #E5E7EB !important;
    }

    .chat-bubble.assistant {
        background: #E5E7EB !important;
        color: #111827 !important;
        margin-left: 0 !important;
        margin-right: auto !important;
        max-width: 85% !important;
        border: 1px solid #D1D5DB !important;
    }

    /* Remove any bottom block background */
    section[data-testid="stBottom"] {
        background: transparent !important;
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
    }

    /* Hide default Streamlit chat icons and material icon fallback text */
    .material-icons,
    .material-icons-outlined,
    .material-symbols-outlined,
    .stChatMessageHeader,
    [data-testid="stChatMessage"] [data-testid="stChatMessageHeader"] {
        display: none !important;
        visibility: hidden !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    /* Remove footer */
    footer {visibility: hidden;}

    /* Fix spacing */
    .block-container {
        padding-bottom: 1rem !important;
    }

    /* Global Styles */
    * {
        font-family: 'Inter', sans-serif !important;
    }

    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    .stApp {
        background: #f8fafc !important;
        color: #111827 !important;
    }

    .block-container {
        padding: 1.5rem 1.5rem 3rem !important;
        max-width: 840px !important;
        background: #F3F4F6 !important;
        border-radius: 24px !important;
        box-shadow: 0 20px 50px rgba(15, 23, 42, 0.08) !important;
        border: 1px solid rgba(148, 163, 184, 0.18) !important;
    }

    .header-container {
        display: flex !important;
        flex-direction: column !important;
        align-items: center !important;
        gap: 8px !important;
        margin-bottom: 18px !important;
        text-align: center !important;
    }

    .logo-circle {
        width: 48px !important;
        height: 48px !important;
        background: linear-gradient(135deg, #007bff, #0056b3) !important;
        border-radius: 50% !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        font-size: 24px !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        box-shadow: 0 8px 24px rgba(0, 123, 255, 0.18) !important;
    }

    .title-section h1 {
        font-size: 36px !important;
        font-weight: 800 !important;
        color: #111827 !important;
        margin-bottom: 4px !important;
        text-align: center !important;
    }

    .subtitle {
        color: #6B7280 !important;
        font-size: 16px !important;
        font-weight: 400 !important;
        margin-bottom: 6px !important;
        text-align: center !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 10px !important;
        flex-wrap: wrap !important;
    }

    .ai-badge {
        background: #00D09C !important;
        color: #0f172a !important;
        padding: 6px 14px !important;
        border-radius: 999px !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        display: inline-block !important;
        box-shadow: none !important;
    }

    /* Chat messages styling */
    .stChatMessage {
        background: transparent !important;
        border: none !important;
        margin-bottom: 12px !important;
        padding: 0 !important;
        box-shadow: none !important;
        word-break: break-word !important;
        white-space: pre-wrap !important;
    }

    .stChatMessage:hover {
        transform: none !important;
        box-shadow: none !important;
    }

    .message-icon {
        font-size: 18px !important;
        margin-right: 10px !important;
        vertical-align: middle !important;
    }

    .stChatMessage[data-testid="user-message"] {
        background: #ffffff !important;
        color: #111827 !important;
        margin-left: auto !important;
        margin-right: 0 !important;
        max-width: 75% !important;
        text-align: left !important;
        border: 1px solid #E5E7EB !important;
        border-radius: 20px !important;
        padding: 16px 18px !important;
    }

    .stChatMessage[data-testid="user-message"] .stMarkdown {
        color: #111827 !important;
        font-weight: 500 !important;
    }

    .stChatMessage[data-testid="assistant-message"] {
        background: #E5E7EB !important;
        color: #111827 !important;
        border: 1px solid #D1D5DB !important;
        margin-left: 0 !important;
        margin-right: auto !important;
        max-width: 85% !important;
        text-align: left !important;
        border-radius: 20px !important;
        padding: 16px 18px !important;
    }

    /* Source citation badge */
    .source-badge {
        background: #4A5568 !important;
        color: #A0AEC0 !important;
        padding: 4px 8px !important;
        border-radius: 8px !important;
        font-size: 11px !important;
        margin-top: 12px !important;
        display: inline-block !important;
        border: 1px solid #28a745 !important;
    }

    /* Chat input styling */
    .stTextInput {
        width: 100% !important;
    }

    .chat-form button {
        background: #007bff !important;
        color: white !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 12px 20px !important;
        font-weight: 600 !important;
    }

    .chat-form button:hover {
        background: #0056b3 !important;
    }

    /* Example questions cards */
    .example-cards {
        display: flex !important;
        gap: 16px !important;
        margin: 2rem 0 !important;
        flex-wrap: wrap !important;
        justify-content: center !important;
    }

    .example-card {
        background: #ffffff !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 16px !important;
        padding: 20px 24px !important;
        cursor: pointer !important;
        transition: all 0.3s ease !important;
        text-align: center !important;
        min-width: 200px !important;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.08) !important;
        position: relative !important;
        overflow: hidden !important;
        color: #111827 !important;
    }

    .example-card:hover {
        background: #EFF6FF !important;
        color: #111827 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.12) !important;
    }

    .example-card .icon {
        font-size: 28px !important;
        margin-bottom: 12px !important;
        display: block !important;
    }

    .example-card .text {
        font-size: 14px !important;
        font-weight: 500 !important;
        color: inherit !important;
    }

    /* Clear conversation button */
    .stButton > button[key="clear"] {
         background: #E53E3E !important;
        color: #ffffff !important;   /* ← make this white */
        border: 1px solid #E53E3E !important;
        border-radius: 16px !important;
        padding: 12px 20px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    .stButton > button[key="clear"]:hover {
        background: linear-gradient(135deg, #C53030, #9B2C2C) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(229, 62, 62, 0.4) !important;
    }

    .stFormSubmitButton > button {
        background: #007bff !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 12px 20px !important;
        font-weight: 600 !important;
        min-height: 48px !important;
    }

.stFormSubmitButton > button:hover {
    background: #0056b3 !important;
    color: #ffffff !important;
}            

    /* Disclaimer */
    .disclaimer {
        background: linear-gradient(135deg, #2D3748, #4A5568) !important;
        border: 1px solid #E53E3E !important;
        border-radius: 16px !important;
        padding: 16px 20px !important;
        margin-top: 2rem !important;
        text-align: center !important;
        color: #A0AEC0 !important;
        font-size: 14px !important;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2) !important;
    }

    .disclaimer .lock-icon {
        color: #E53E3E !important;
        margin-right: 8px !important;
    }

    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 6px !important;
    }

    ::-webkit-scrollbar-track {
        background: #1E2A38 !important;
    }

    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #007bff, #0056b3) !important;
        border-radius: 3px !important;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: #0056b3 !important;
    }

    /* Smooth scroll */
    html {
        scroll-behavior: smooth !important;
    }

    /* Loading spinner */
    .stSpinner > div > div {
        border-color: #007bff !important;
    }

    /* Success messages */
    .stSuccess {
        background: linear-gradient(135deg, rgba(40, 167, 69, 0.1), rgba(34, 197, 94, 0.1)) !important;
        border: 1px solid #28a745 !important;
        color: #28a745 !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 16px rgba(40, 167, 69, 0.1) !important;
    }

    /* Warning messages */
    .stWarning {
        background: linear-gradient(135deg, rgba(229, 62, 62, 0.1), rgba(197, 48, 48, 0.1)) !important;
        border: 1px solid #E53E3E !important;
        color: #E53E3E !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 16px rgba(229, 62, 62, 0.1) !important;
    }

    /* Info messages */
    .stInfo {
        background: linear-gradient(135deg, rgba(0, 123, 255, 0.1), rgba(0, 102, 204, 0.1)) !important;
        border: 1px solid #007bff !important;
        color: #007bff !important;
        border-radius: 16px !important;
        box-shadow: 0 4px 16px rgba(0, 123, 255, 0.1) !important;
    }
                
    /* Fix chat send button */
    [data-testid="stChatInput"] button {
        background: #00D09C !important;
        color: #ffffff !important;
        border-radius: 50% !important;
    }
    [data-testid="stChatInput"] {
        background: #ffffff !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 16px !important;
    }

    /* Fix icon color inside send button */
    [data-testid="stChatInput"] svg {
        fill: #ffffff !important;
    }
                

    /* Example question buttons */
    .stExpander, .stExpanderHeader, .stExpanderContent {
        background: #ffffff !important;
        color: #111827 !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 16px !important;
    }

    .stExpanderHeader button {
        color: #111827 !important;
    }

    .stButton > button {
        background: #ffffff !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 16px !important;
        color: #111827 !important;
        padding: 16px 20px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08) !important;
        height: auto !important;
        min-height: 60px !important;
    }

    .stButton > button:hover {
        background: #EFF6FF !important;
        color: #111827 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.12) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .fade-in {
        animation: fadeIn 0.5s ease-out !important;
    }

    /* Mobile responsive */
    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        .example-cards {
            flex-direction: column !important;
            align-items: center !important;
        }

        .example-card {
            min-width: 280px !important;
        }

        .stChatInput {
            width: 95% !important;
        }

        .header-container {
            flex-direction: column !important;
            text-align: center !important;
        }

        .title-section h1 {
            text-align: center !important;
        }

        .subtitle {
            text-align: center !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    st.set_page_config(page_title="Groww Fund Assistant", layout="centered")

    # Custom title with Groww styling
    st.markdown("""
    <div class="header-container">
        <div class="logo-circle">G</div>
        <div class="title-section">
            <h1>Groww Fund Assistant</h1>
            <div class="subtitle">
                Your AI-powered mutual fund guide
                <span class="ai-badge">Powered by Gemini AI</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Load index once and cache it
    if st.session_state.index is None:
        with st.spinner("Loading knowledge base..."):
            st.session_state.index = load_index()

    # Display conversation history with custom styling
    for message in st.session_state.messages:
        render_message(message)

    # Chat input for new questions
    with st.form("chat_form", clear_on_submit=True):
        user_query = st.text_input(
            "Ask a mutual fund question",
            placeholder="Ask about expense ratio, exit load, ELSS lock-in, NAV, or risk management...",
            key="user_prompt",
        )
        submitted = st.form_submit_button("Send")

    if submitted and user_query:
        process_prompt(user_query)

    # Example questions for quick interaction
    if not st.session_state.messages:
        st.markdown(
            '<div style="text-align: center; margin: 2rem 0; color: #333333; font-size: 18px;">💡 Try these example questions:</div>',
            unsafe_allow_html=True,
        )

        cols = st.columns(3)
        example_data = [
            ("📊", "What is expense ratio?", "What is expense ratio?"),
            ("📋", "What is exit load?", "What is exit load?"),
            ("🔒", "What is ELSS lock-in?", "What is ELSS lock-in?"),
        ]

        for i, (icon, display_text, question) in enumerate(example_data):
            with cols[i]:
                if st.button(f"{icon} {display_text}", key=f"example_{i}"):
                    process_prompt(question)

    # Clear conversation button
    if st.session_state.messages:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🗑️ Clear Conversation", key="clear", help="Start a new conversation"):
                st.session_state.messages = []
                st.session_state.index = None
                st.rerun()

    # Disclaimer
    st.markdown("""
    <div class="disclaimer">
        <span class="lock-icon">🔒</span>
        Disclaimer: Facts-only. No investment advice. All answers sourced from official documents.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
