# 🎓 VisuLearn AI

> **AI-powered accessible education platform** for visually impaired, dyslexic, illiterate, and rural students.

VisuLearn AI transforms complex educational materials into:
- 📝 **Simplified Notes** — AI-powered text simplification to Grade 6 reading level
- 📊 **Auto-Generated Diagrams** — Mermaid.js flowcharts, hierarchies, and cycles
- 🔊 **Audio Narration** — Text-to-speech in 7+ languages
- 🎯 **Gamified Quizzes** — Accessible MCQs with emoji-based answer cards

---

## ⚡ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. (Optional) Install & start Ollama for AI processing
```bash
# Download from https://ollama.com
ollama pull llama3
ollama serve
```
> **Note:** The app works in **demo mode** without Ollama — all features are functional with pre-built fallbacks.

### 3. Run the app
```bash
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## 📁 Project Structure

```
VisuLearn AI/
├── app.py                      # 🚀 Main Streamlit application
├── requirements.txt            # Python dependencies
├── .env                        # Environment configuration
├── .streamlit/
│   └── config.toml             # Streamlit theme (dark, accessible)
├── config/
│   ├── settings.py             # Centralized app settings
│   └── prompts.py              # All AI prompt templates
├── agents/
│   ├── orchestrator.py         # 🎯 Routes tasks to sub-agents
│   ├── content_agent.py        # 📝 Text simplification
│   ├── diagram_agent.py        # 📊 Mermaid diagram generation
│   ├── audio_agent.py          # 🔊 TTS narration
│   └── quiz_agent.py           # 🎯 Quiz generation
├── components/
│   ├── styles.py               # 🎨 CSS design system
│   ├── mermaid_renderer.py     # 📊 Mermaid.js Streamlit component
│   └── gamification.py         # 🏆 Progress, badges, quiz UI
├── utils/
│   ├── text_processing.py      # PDF extraction, OCR, chunking
│   └── audio_utils.py          # TTS generation, caching
├── uploads/                    # Uploaded files (auto-created)
├── cache/                      # Audio & processing cache
└── outputs/                    # Generated files
```

---

## 🤖 Architecture

```
User Upload (PDF / Image / Text)
    ↓
┌─────────────────────┐
│   Orchestrator       │  ← Routes to specialized agents
└──┬──┬──┬──┬─────────┘
   │  │  │  │
   ↓  ↓  ↓  ↓
┌────┐┌────┐┌────┐┌────┐
│Note││Diag││Aud ││Quiz│
│Agent││Agent││Agent││Agent│
└────┘└────┘└────┘└────┘
   │  │  │  │
   ↓  ↓  ↓  ↓
┌─────────────────────┐
│  Unified Response    │
│  {notes, diagram,    │
│   audio, quiz}       │
└─────────────────────┘
    ↓
┌─────────────────────┐
│  Streamlit UI        │
│  📝 📊 🔊 🎯 tabs   │
└─────────────────────┘
```

---

## ♿ Accessibility Features

| Feature                    | Implementation                           |
|:--------------------------|:-----------------------------------------|
| **Audio-First Mode**       | Toggle to auto-play narration            |
| **High Contrast**          | WCAG AAA contrast ratios                 |
| **Dyslexia Font**          | OpenDyslexic font toggle                 |
| **Dynamic Text Sizing**    | Small / Medium / Large / XL              |
| **Keyboard Navigation**    | `?` opens help, tab navigation           |
| **Screen Reader Support**  | ARIA labels on all interactive elements  |
| **Icon-Based Navigation**  | Minimal text, universal icons            |
| **Positive-Only Feedback** | No punishment in quizzes                 |
| **Multilingual TTS**       | English, Hindi, Spanish, Bengali, Tamil  |

---

## 🛠️ Tech Stack

| Component         | Technology            |
|:-----------------|:---------------------|
| Frontend          | Streamlit             |
| AI Orchestration  | LangChain             |
| LLM               | Llama 3 via Ollama    |
| Embeddings        | Sentence Transformers |
| Vector DB         | FAISS                 |
| Diagrams          | Mermaid.js            |
| Text-to-Speech    | gTTS                  |
| PDF Processing    | PyPDF2 + pdfplumber   |
| OCR               | Tesseract             |

---

## 📝 Configuration

Edit `.env` to customize:

```env
LLM_MODEL=llama3             # AI model (llama3, mistral, gemma, etc.)
LLM_TEMPERATURE=0.3          # Lower = more factual
TARGET_READING_LEVEL=6       # Grade level for simplified output
DEFAULT_LANGUAGE=en           # TTS language code
TTS_ENGINE=gtts               # gtts or coqui
```

---

## 🗺️ Development Roadmap

### Phase 1 ✅ Foundation
- [x] Multi-agent architecture
- [x] Document upload (PDF/image/text)
- [x] Content simplification
- [x] Streamlit UI with dark theme

### Phase 2 ✅ AI Processing
- [x] Diagram generation (Mermaid.js)
- [x] Audio narration (gTTS)
- [x] Quiz generation
- [x] Demo mode fallbacks

### Phase 3 ✅ Accessibility
- [x] High contrast mode
- [x] Dyslexia font toggle
- [x] Dynamic font sizing
- [x] Icon-based navigation
- [x] Audio-first mode
- [x] Positive-only quiz feedback

### Phase 4 🔜 Advanced
- [ ] RAG with FAISS vector search
- [ ] Multilingual content translation
- [ ] Offline mode (PWA)
- [ ] Spaced repetition quizzes

### Phase 5 🔜 Deployment
- [ ] Docker containerization
- [ ] Raspberry Pi offline deployment
- [ ] Teacher dashboard
- [ ] User analytics

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is open-source and available for educational use.

---

> Built with ❤️ for accessible education — **VisuLearn AI © 2026**
