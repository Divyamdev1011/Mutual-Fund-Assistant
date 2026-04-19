# 🤖 Mutual Fund FAQ Assistant

A sophisticated AI-powered chatbot with a **Groww-inspired fintech UI** that provides factual answers about mutual funds using official documents and web sources.

## ✨ Key Features

### 🎨 **Groww-Inspired Fintech Design**
- **Dark Theme**: Deep navy background (#0d0f14) with card surfaces (#1a1d26)
- **Groww Green Accents**: #00d09c for buttons, highlights, and active states
- **Modern Typography**: Inter font family with bold 32px headings
- **Smooth Animations**: Fade-in effects and hover transitions
- **Mobile Responsive**: Optimized for all device sizes

### 🧠 **Intelligent Q&A System**
- **Multi-Source Knowledge Base**: 22+ HDFC mutual fund PDFs + live SEBI/AMFI web content
- **Conversational Interface**: Chat-based Q&A with follow-up question support
- **Smart Search**: TF-IDF vectorization for semantic matching
- **Gemini AI Integration**: Generates concise, factual answers using Google Gemini 1.5 Flash
- **Fact-Only Mode**: Strictly refuses investment advice requests
- **Source Attribution**: Every answer cites its official source

### 💬 **Enhanced User Experience**
- **Chat History**: Maintains conversation context across sessions
- **Example Questions**: Interactive cards with icons (📊📋🔒)
- **Session Management**: Clear conversation button with confirmation
- **Loading States**: Beautiful spinners and progress indicators
- **Error Handling**: Graceful fallbacks for API failures

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Free Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API key"
3. Copy your API key

### 3. Set API Key & Run
```bash
# Option A: Environment variable (recommended)
set GEMINI_API_KEY=your_api_key_here
streamlit run app.py

# Option B: Enter in-app (one-time setup)
streamlit run app.py
```

### 4. Add Your Documents
Place mutual fund PDFs in the `data/` folder:
```
data/
├── HDFC_Flexi_Cap_Fund.pdf
├── SBI_Bluechip_Fund.pdf
├── KIM_HDFC_ELSS.pdf
└── ... (any mutual fund documents)
```

## 🎯 How It Works

1. **Document Processing**: Extracts and chunks text from PDFs and web URLs
2. **Smart Indexing**: Creates TF-IDF search index for fast retrieval
3. **Question Analysis**: Uses AI to understand and match user queries
4. **Factual Answers**: Generates responses based only on official sources
5. **Source Citation**: Every answer includes document attribution

## 🎨 UI Design System

### Colors (Groww-Inspired)
- **Primary Background**: `#0d0f14` (Deep Navy)
- **Card Surface**: `#1a1d26` (Dark Gray)
- **Accent Green**: `#00d09c` (Groww Green)
- **Warning Red**: `#eb5757` (Error States)
- **Text Primary**: `#ffffff` (White)
- **Text Secondary**: `#8b8fa8` (Muted Gray)

### Typography
- **Font Family**: Inter (Google Fonts)
- **Heading**: 32px Bold
- **Body**: 16px Regular
- **Small**: 14px Medium

### Components
- **Chat Messages**: Rounded cards with left/right alignment
- **Input Bar**: Sticky bottom pill-shaped input
- **Buttons**: Green hover effects with smooth transitions
- **Example Cards**: Icon + text with hover animations

## 📱 Usage Examples

**Try these questions:**
- "What is expense ratio of HDFC Flexi Cap Fund?"
- "What is exit load?"
- "What is ELSS lock-in period?"
- "How does riskometer work?"

**Follow-up questions work too:**
- "Can you explain that in simpler terms?"
- "What are the tax benefits?"
- "Show me more details about this fund."

## 🔒 Compliance & Safety

- **Facts-Only**: Strictly avoids investment recommendations
- **Official Sources**: SEBI, AMFI, and regulated financial institutions
- **No Personal Advice**: Redirects advice requests to official channels
- **Transparent Attribution**: Every answer cites its source document

## 🛠️ Technical Details

### Dependencies
- **Streamlit**: Web UI framework
- **PyPDF2**: PDF text extraction
- **scikit-learn**: TF-IDF vectorization
- **google-generativeai**: Gemini AI integration
- **requests**: Web content fetching

### Architecture
- **Frontend**: Streamlit with custom CSS
- **Backend**: Python with AI integration
- **Search**: TF-IDF semantic matching
- **Storage**: In-memory document indexing
- **API**: Google Gemini 1.5 Flash (free tier)

## 🤝 Contributing

Feel free to enhance the UI, add more document sources, or improve the AI responses. The codebase is designed for easy extension.

## 📄 License

This project is open-source and available under the MIT License.

---

**Built with ❤️ for financial literacy and responsible AI use.**

```bash
streamlit run app.py
```

Then ask questions like:
- "What is expense ratio of SBI Bluechip Fund?"
- "What is exit load?"
- "What is ELSS lock-in?"

## Project Structure

```
.
├── app.py                 # Streamlit frontend
├── pdf_reader.py         # PDF extraction
├── preprocess.py         # Text cleaning & chunking
├── search.py             # TF-IDF search + Gemini integration
├── requirements.txt      # Dependencies
├── README.md             # This file
├── .env.example          # API key template
└── data/                 # PDF folder
```

## How It Works

1. **Load PDFs** → Extract text from `data/` folder
2. **Preprocess** → Clean, chunk into 200-300 word pieces
3. **Search** → Match user query with TF-IDF to find best chunk
4. **Generate** → Use Gemini API to create factual 2-3 sentence answer
5. **Return** → Show answer + source + update date

## API Limits

- **Gemini Free API**: 60 requests/minute
- Works fine for this use case

## Notes

- Without API key, app returns raw PDF snippets
- App refuses investment advice requests automatically
- All answers cite their source (PDF filename)
- Handles empty/invalid queries gracefully
