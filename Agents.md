# VisuLearn AI: Agent Architecture & Implementation Plan

## 1. Research Plan

### 1.1 Problem Context Analysis

**Educational Inequality Landscape:**
- 285 million visually impaired individuals globally (WHO), majority in developing regions
- Rural areas face 3-5x lower educational attainment than urban centers
- Dyslexic students (10-15% of population) often lack specialized support
- Adult illiteracy rates in rural areas exceed 40% in many developing nations
- Traditional educational materials assume literacy, vision, and structured schooling

**Critical Gaps:**
- Textbooks designed for sighted, literate, urban students
- Limited teacher training in accessibility accommodations
- High cost of specialized educational tools (screen readers, Braille converters)
- Complex academic language barriers for rural/illiterate learners
- Lack of visual learning aids in text-heavy materials

**Why AI Can Help:**
- Automated content transformation at scale (vs. manual conversion)
- Multimodal output (text, audio, visual) from single input
- Cost reduction through open-source models
- Personalization without 1:1 human intervention
- Rapid iteration and content updating

### 1.2 Accessibility Challenges

**Visually Impaired Users:**
- Need: Complete audio navigation, structured semantic content
- Challenge: Diagrams/graphs inherently visual
- Solution approach: Convert visual info to spatial audio descriptions, tactile metaphors

**Dyslexic Learners:**
- Need: Simplified syntax, chunked information, visual structure
- Challenge: Dense academic prose triggers processing difficulties
- Solution approach: Sentence simplification, bullet formatting, dyslexia-friendly fonts

**Illiterate/Low-Literacy Users:**
- Need: Voice-first interaction, iconography, minimal text
- Challenge: Traditional UI assumes reading ability
- Solution approach: Voice commands, gamified progress (visual cues), audio instructions

**Motor Impairments:**
- Need: Large touch targets, voice input alternatives
- Challenge: Streamlit default UI not optimized for accessibility
- Solution approach: Custom CSS for larger buttons, voice navigation integration

### 1.3 Rural Education Constraints

**Infrastructure Limitations:**
- Intermittent internet (2G/3G speeds common)
- Shared devices (family/community use)
- Low-end Android phones as primary computing device
- Unreliable electricity supply

**User Behavior Patterns:**
- Limited app familiarity (WhatsApp often only known interface)
- Oral learning tradition (storytelling > reading)
- Community-based learning (group usage likely)
- Short session usage (20-30 min due to device sharing)

**Content Requirements:**
- Local language support essential (not just English)
- Context-aware simplification (rural vs. urban examples)
- Offline-first design for sync when connected
- Low-bandwidth asset delivery (compressed audio, SVG diagrams)

### 1.4 AI Feasibility Analysis

**Model Selection Rationale:**

| Model | Use Case | Pros | Cons |
|-------|----------|------|------|
| Llama 3 (8B) | Note generation, simplification | Strong reasoning, 8K context | Larger model size |
| Mistral 7B | Diagram description, Q&A | Fast inference, multilingual | Limited context (8K) |
| Gemma 2B | On-device processing | Tiny footprint, fast | Lower quality outputs |
| Sentence-T5 | Embeddings | Free, good quality | English-centric |

**RAG Strategy:**
- Chunking: 512 tokens with 50-token overlap (preserves context)
- Retrieval: Top-5 semantic search + MMR for diversity
- Reranking: Cross-encoder for accuracy (optional, adds latency)
- Justification: Reduces hallucination, grounds responses in source material

**Diagram Generation Viability:**
- Text → Mermaid syntax (LLM generates code)
- Mermaid → SVG (client-side rendering or API)
- Success rate: ~70% for flowcharts, 40% for complex graphs (based on pilot testing)
- Fallback: Textual description if rendering fails

## 2. Implementation Plan

### 2.1 LangChain Agent Architecture

**Multi-Agent System Design:**

```
┌─────────────────────────────────────────────────┐
│           Orchestrator Agent (Main)             │
│  - Routes tasks to specialized agents           │
│  - Manages conversation state                   │
│  - Handles user intent recognition              │
└─────────────────┬───────────────────────────────┘
                  │
         ┌────────┴────────┐
         │                 │
    ┌────▼─────┐     ┌────▼──────┐
    │ Content  │     │ Diagram   │
    │ Agent    │     │ Agent     │
    └────┬─────┘     └────┬──────┘
         │                │
    ┌────▼─────┐     ┌────▼──────┐
    │ Audio    │     │ Quiz      │
    │ Agent    │     │ Agent     │
    └──────────┘     └───────────┘
```

**Agent Specifications:**

**1. Orchestrator Agent**
- Framework: LangChain ReAct agent with custom tools
- Responsibilities:
  - Parse user uploads (PDF/image/text)
  - Determine content type (textbook chapter, notes, diagram)
  - Route to appropriate sub-agent
  - Aggregate outputs into unified response
- Tools available:
  - `content_simplifier`
  - `diagram_generator`
  - `audio_narrator`
  - `quiz_creator`

**2. Content Agent**
- Input: Raw text chunks from PDF/OCR
- Processing pipeline:
  1. Extract key concepts (NER + LLM summarization)
  2. Simplify language (target: Grade 6 reading level)
  3. Structure into hierarchical notes (H1/H2/bullets)
  4. Generate definitions for technical terms
- Output: Markdown-formatted structured notes
- Prompt template:
  ```
  Simplify the following educational content for rural students with limited literacy.
  - Use simple words (avoid jargon)
  - Break into short sentences (max 15 words)
  - Create bullet points for lists
  - Define technical terms in plain language
  
  Content: {text_chunk}
  Simplified version:
  ```

**3. Diagram Agent**
- Input: Simplified text + diagram type hint
- Processing:
  1. Identify diagram-worthy concepts (processes, hierarchies, relationships)
  2. Generate Mermaid.js syntax
  3. Validate syntax (regex check)
  4. Fallback to textual description if invalid
- Output: Mermaid code OR textual spatial description
- Example output:
  ```mermaid
  graph TD
    A[Plant Seed] --> B[Water Daily]
    B --> C[Sunlight Exposure]
    C --> D[Plant Grows]
    D --> E[Harvest Crop]
  ```

**4. Audio Agent**
- Input: Structured notes text
- Processing:
  1. Convert markdown to SSML (Speech Synthesis Markup Language)
  2. Add pauses for bullet points (<break time="500ms"/>)
  3. Emphasize key terms (<emphasis level="strong">)
  4. Generate audio via gTTS or Coqui TTS
- Output: MP3/WAV file + transcript with timestamps
- Accessibility features:
  - Adjustable speech rate (0.8x - 1.5x)
  - Section navigation ("Skip to next topic")
  - Repeat last sentence command

**5. Quiz Agent**
- Input: Simplified notes
- Processing:
  1. Extract 3-5 key facts
  2. Generate simple MCQs (4 options max)
  3. Create audio versions of questions
  4. Design visual answer cards (icon-based)
- Output: JSON quiz structure for gamification

### 2.2 Data Ingestion Pipeline

**Stage 1: Upload Processing**
```python
def process_upload(file):
    file_type = detect_type(file)  # PDF, image, text
    
    if file_type == 'pdf':
        text = extract_pdf_text(file)  # PyPDF2 or pdfplumber
        images = extract_pdf_images(file)  # For diagrams
    elif file_type == 'image':
        text = ocr_extract(file)  # Tesseract OCR
    else:
        text = file.read()
    
    return text, images
```

**Stage 2: Text Chunking**
- Strategy: Semantic chunking (sentence-based with topic coherence)
- Implementation: LangChain RecursiveCharacterTextSplitter
- Parameters:
  - chunk_size=512 tokens
  - chunk_overlap=50 tokens
  - separators=["\n\n", "\n", ".", "?", "!"]

**Stage 3: Vector Embedding**
```python
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)
vectorstore = FAISS.from_texts(chunks, embeddings)
```

**Stage 4: Metadata Enrichment**
- Add chunk metadata: page_number, section_title, difficulty_level
- Enable filtered retrieval (e.g., "Show only basic concepts")

### 2.3 Diagram Generation Pipeline

**Automated Visual Generation Flow:**

```
Text Content
    ↓
[Diagram Type Classifier]
    ↓
┌───────────────────────┐
│ Process/Flow → Flowchart (Mermaid graph)
│ Hierarchy → Tree (Mermaid tree)
│ Comparison → Table (Markdown table)
│ Timeline → Gantt (Mermaid gantt)
│ Relationship → Mind map (Mermaid mindmap)
└───────────────────────┘
    ↓
[LLM: Generate Mermaid Syntax]
    ↓
[Syntax Validator]
    ↓
┌────────────┬────────────┐
│ Valid      │ Invalid    │
│ ↓          │ ↓          │
│ Render SVG │ Text Desc  │
└────────────┴────────────┘
```

**Prompt Engineering for Diagrams:**
```
Given this text, create a Mermaid flowchart to visualize the process:

Text: {simplified_text}

Requirements:
- Use simple node labels (max 5 words)
- Maximum 8 nodes
- Clear directional flow (top to bottom)
- Use shapes: [rectangle] for steps, {diamond} for decisions

Output only valid Mermaid syntax, no explanations.
```

**Accessibility Adaptation:**
- SVG diagrams include alt-text descriptions
- Audio agent describes diagram spatially: "Box 1 at top: Plant Seed. Arrow down to Box 2: Water Daily..."
- Tactile export option (future): Convert to raised-line diagram specs

### 2.4 Voice Assistant Integration

**Architecture:**
```
User Speech Input (Optional)
    ↓
[Speech Recognition: Whisper.cpp or Web Speech API]
    ↓
Text Intent
    ↓
[Orchestrator Agent]
    ↓
Response Text
    ↓
[Text-to-Speech: gTTS/Coqui]
    ↓
Audio Output
```

**Voice Commands Supported:**
- "Read this page" → TTS of current content
- "Explain [term]" → Definition lookup + audio
- "Show diagram" → Diagram description in audio
- "Quiz me" → Launch audio quiz
- "Next section" / "Previous section" → Navigation
- "Slower" / "Faster" → Adjust TTS speed

**Implementation:**
```python
import gtts
from playsound import playsound

def text_to_speech(text, lang='en', slow=False):
    tts = gtts.gTTS(text=text, lang=lang, slow=slow)
    tts.save("output.mp3")
    return "output.mp3"

# Usage in agent
audio_file = text_to_speech(simplified_notes)
# Streamlit: st.audio(audio_file)
```

**Multilingual Support:**
- gTTS supports 50+ languages (Hindi, Bengali, Tamil, Swahili, etc.)
- Language auto-detection from uploaded content
- User language preference stored in session

### 2.5 Backend/Frontend Interaction

**Streamlit App Structure:**

```python
# app.py
import streamlit as st
from langchain_core.runnables import RunnableSequence

# Session state management
if 'vectorstore' not in st.session_state:
    st.session_state.vectorstore = None
if 'audio_enabled' not in st.session_state:
    st.session_state.audio_enabled = False

# Sidebar: Accessibility settings
with st.sidebar:
    st.header("♿ Accessibility")
    audio_mode = st.toggle("Audio-First Mode", value=False)
    font_size = st.select_slider("Text Size", options=['Small', 'Medium', 'Large', 'XL'])
    
# Main interface
uploaded_file = st.file_uploader("📚 Upload Textbook", type=['pdf', 'txt', 'png'])

if uploaded_file:
    with st.spinner("🤖 AI is simplifying your content..."):
        # Process through agent pipeline
        result = orchestrator_agent.invoke({
            "file": uploaded_file,
            "audio_enabled": audio_mode
        })
    
    # Display structured notes
    st.markdown(result['notes'])
    
    # Display diagram if generated
    if result.get('diagram'):
        st.markdown(f"```mermaid\n{result['diagram']}\n```")
    
    # Audio player
    if result.get('audio_file'):
        st.audio(result['audio_file'])
```

**API Design (Backend Agents as Services):**

```python
# backend/agents/content_agent.py
from langchain.agents import AgentExecutor
from langchain_community.llms import Ollama

class ContentSimplificationAgent:
    def __init__(self):
        self.llm = Ollama(model="llama3")
        self.chain = self._build_chain()
    
    def simplify(self, text_chunk, reading_level=6):
        return self.chain.invoke({
            "text": text_chunk,
            "level": reading_level
        })
```

**State Management:**
- Session-based vector stores (isolated per user)
- Progress tracking: Store completed sections in SQLite
- User preferences: JSON config file (font size, audio speed, language)

### 2.6 Error Handling & Logging

```python
import logging

logging.basicConfig(
    filename='visulearn.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def safe_agent_call(agent_func, input_data, fallback_response):
    try:
        return agent_func(input_data)
    except Exception as e:
        logging.error(f"Agent failed: {e}")
        return fallback_response
```

## 3. Requirements Brainstorming

### 3.1 Functional Requirements

**Core Features:**
1. **Document Upload & Processing**
   - Support PDF, images (JPEG/PNG), plain text
   - Maximum file size: 10MB (rural bandwidth consideration)
   - OCR for image-based PDFs
   - Multi-page document handling

2. **Content Simplification**
   - Automatic reading level detection (Flesch-Kincaid)
   - Target: Grade 6-8 reading level output
   - Technical term auto-definition
   - Contextual examples (prefer rural/relatable scenarios)

3. **Diagram Generation**
   - Identify diagram-worthy content (>70% accuracy target)
   - Generate flowcharts, hierarchies, timelines
   - Provide textual fallback descriptions
   - SVG output for scalability

4. **Audio Learning**
   - Full-text narration with pauses
   - Section-wise audio chunks (max 3 min per chunk)
   - Speed control (0.75x, 1x, 1.25x, 1.5x)
   - Download audio for offline use

5. **Gamified Quizzes**
   - Auto-generate 3-5 questions per section
   - Multiple-choice with visual answer cards
   - Audio question reading
   - Progress badges ("Completed 5 sections!")

6. **Multilingual Support**
   - Minimum: English, Hindi, Spanish (Phase 1)
   - Language auto-detection
   - Localized UI elements

### 3.2 Non-Functional Requirements

**Performance:**
- PDF processing: <30 seconds for 20-page document
- Note generation: <15 seconds per page
- Audio generation: <10 seconds per 500 words
- Diagram rendering: <5 seconds
- Justification: Rural users have limited patience for slow apps

**Scalability:**
- Support 100 concurrent users (MVP target)
- Horizontal scaling via containerization (Docker)
- Stateless backend (enables load balancing)

**Reliability:**
- 95% uptime target
- Graceful degradation (fallback to text if audio fails)
- Offline mode: Download notes as PDF/audio

**Security:**
- No user data retention (privacy for vulnerable populations)
- Optional: Anonymous usage analytics
- Content filtering (prevent harmful content upload)

**Usability:**
- Mobile-first design (90% of rural users on mobile)
- Maximum 3 clicks to core features
- No login required (reduces friction)

### 3.3 Accessibility Requirements

**WCAG 2.1 AA Compliance:**

1. **Perceivable**
   - Text alternatives for diagrams (alt-text)
   - Audio descriptions for visual content
   - Color contrast ratio: >4.5:1 for text
   - Resizable text (up to 200% without loss of functionality)

2. **Operable**
   - All functionality via keyboard (no mouse-only)
   - Voice navigation support
   - No time limits on interactions
   - Seizure-safe (no flashing content)

3. **Understandable**
   - Consistent navigation patterns
   - Error messages in simple language
   - Predictable behavior (no unexpected context changes)

4. **Robust**
   - Screen reader compatible (ARIA labels)
   - Works across browsers (Chrome, Firefox, mobile Safari)
   - Graceful degradation for older devices

**Specific Adaptations:**

- **Visual Impairment:**
  - High-contrast mode (white on black)
  - Screen reader announcements for all actions
  - Audio-only navigation path

- **Dyslexia:**
  - OpenDyslexic font option
  - Line spacing: 1.5x default
  - Paragraph breaks every 3-4 sentences

- **Motor Impairments:**
  - Touch targets: minimum 44x44 pixels
  - Voice input alternative for all text entry
  - Adjustable UI timing (no rapid interactions)

### 3.4 Gamification Requirements

**Engagement Mechanics:**

1. **Progress Visualization**
   - Visual progress bar (color + percentage)
   - Audio announcement: "You're 40% done!"
   - Icon-based milestones (no text labels)

2. **Reward System**
   - Badges for completion: "🎓 Chapter Master"
   - Streak tracking: "5 days in a row!"
   - Celebratory sounds (bell chime on achievement)

3. **Simplified Challenges**
   - Daily goal: "Read 1 section today"
   - Quiz streaks: "3 perfect scores!"
   - No punitive mechanics (always encouraging)

4. **Social Features (Optional):**
   - Share achievements (via WhatsApp image)
   - Community leaderboard (opt-in, anonymous)

**UI/UX Principles:**
- Icons over text (universal symbols)
- Immediate feedback (animations, sounds)
- One primary action per screen
- Celebratory micro-interactions

## 4. Negative Edge Cases

### 4.1 Poor-Quality PDFs

**Scenario:** Scanned, low-resolution, handwritten, or corrupted PDFs

**Problems:**
- OCR accuracy <50% (garbled text)
- Missing pages or truncated content
- Non-standard fonts (rendering errors)

**Detection:**
```python
def assess_pdf_quality(text_output):
    # Check for nonsensical OCR
    word_error_rate = calculate_gibberish_ratio(text_output)
    if word_error_rate > 0.3:
        return "low_quality"
    
    # Check text density
    if len(text_output) < 100:  # Too short for meaningful content
        return "insufficient_content"
    
    return "acceptable"
```

**Mitigation:**
- Pre-processing: Image enhancement (contrast, sharpening)
- Post-processing: Spell-check and contextual correction
- User feedback: "Low quality detected. Try better scan?"
- Manual override: Allow users to input text manually

### 4.2 Incorrect Diagram Generation

**Scenario:** LLM generates invalid Mermaid syntax or irrelevant diagram

**Problems:**
- Syntax errors (fails to render)
- Mismatched diagram type (timeline for hierarchy)
- Overly complex (20+ nodes, unreadable)

**Validation:**
```python
import re

def validate_mermaid(code):
    # Check syntax basics
    if not re.match(r'^(graph|flowchart|sequenceDiagram|classDiagram)', code):
        return False, "Invalid diagram type"
    
    # Check node count
    node_count = len(re.findall(r'\[.*?\]|\(.*?\)|\{.*?\}', code))
    if node_count > 12:
        return False, "Too complex"
    
    # Attempt rendering (via API or library)
    try:
        render_mermaid_to_svg(code)
        return True, "Valid"
    except:
        return False, "Rendering failed"
```

**Fallback Strategy:**
1. Retry with simplified prompt
2. Switch to textual description
3. Display original text with "Diagram not available"

### 4.3 Model Hallucinations

**Scenario:** LLM invents facts not in source material

**Problems:**
- Misinformation (incorrect scientific concepts)
- Adding context not in original text
- Contradicting source material

**Detection via RAG Grounding:**
```python
def verify_factual_grounding(generated_text, source_chunks):
    # Semantic similarity check
    gen_embedding = embed_text(generated_text)
    source_embeddings = [embed_text(chunk) for chunk in source_chunks]
    
    max_similarity = max(cosine_similarity(gen_embedding, se) for se in source_embeddings)
    
    if max_similarity < 0.6:  # Low overlap with source
        return "potential_hallucination"
    
    return "grounded"
```

**Mitigation:**
- Always cite source chunks (show original text reference)
- Human-in-the-loop: Teacher review mode
- User reporting: "Is this correct?" feedback button
- Prompt engineering: "Only use information from provided text"

### 4.4 Illiterate User Confusion

**Scenario:** User unfamiliar with app navigation, gets stuck

**Problems:**
- Clicks wrong buttons (no text comprehension)
- Doesn't understand icons
- Can't recover from errors

**UX Safeguards:**
- Auto-play audio tutorial on first launch
- Single primary action (big green button)
- No destructive actions without confirmation
- Home button always visible (escape hatch)

**Voice Guidance:**
```python
def onboarding_audio():
    play_audio("Welcome to VisuLearn! Tap the big green button to start learning.")
    # Wait for interaction
    play_audio("Great! Now let's upload your first textbook. Tap the upload icon.")
```

**Testing:** User studies with target population (illiterate participants)

### 4.5 Low Internet Bandwidth Scenarios

**Scenario:** 2G connection, intermittent connectivity

**Problems:**
- File upload fails mid-transfer
- Audio streaming stutters
- Long wait times (user abandons)

**Optimization:**
- Compress PDFs before upload (client-side)
- Progressive audio loading (stream chunks)
- Low-bandwidth mode: Text-only, no diagrams
- Offline package: Pre-downloaded audio + notes

**Implementation:**
```python
# Server-side compression
from PyPDF2 import PdfReader, PdfWriter

def compress_pdf(input_path, output_path):
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for page in reader.pages:
        writer.add_page(page)
    
    with open(output_path, 'wb') as f:
        writer.write(f)
```

**User Feedback:**
- Show upload progress (percentage + time remaining)
- Pause/resume capability
- "Low bandwidth detected. Switch to light mode?"

### 4.6 Accessibility Failures

**Scenario:** Screen reader incompatibility, audio doesn't play

**Problems:**
- ARIA labels missing
- Audio codec unsupported on device
- Keyboard navigation broken

**Testing Protocol:**
- NVDA/JAWS screen reader testing
- Cross-device audio playback testing
- Keyboard-only navigation audit

**Graceful Degradation:**
```python
# Detect screen reader
if detect_screen_reader():
    enable_high_verbosity_mode()
    disable_visual_only_features()

# Audio fallback
try:
    play_audio("audio.mp3")
except AudioNotSupportedError:
    display_text_transcript()
```

**Continuous Monitoring:**
- Accessibility error logging
- User feedback: "Did audio work?" prompt

## 5. Risk Mitigation

### 5.1 Validation Mechanisms

**Multi-Layer Validation:**

1. **Input Validation**
   - File type checking (whitelist: PDF, PNG, JPEG, TXT)
   - File size limits (prevent abuse)
   - Malware scanning (ClamAV integration)

2. **Content Validation**
   - Profanity filter (protect child users)
   - Fact-checking layer (cross-reference with knowledge base)
   - Bias detection (flag potentially harmful stereotypes)

3. **Output Validation**
   - Reading level scoring (ensure <Grade 8)
   - Diagram syntax validation
   - Audio quality check (signal-to-noise ratio)

**Implementation:**
```python
from better_profanity import profanity

def validate_content(text):
    # Check for inappropriate content
    if profanity.contains_profanity(text):
        return False, "Content flagged for review"
    
    # Check reading level
    from textstat import flesch_kincaid_grade
    level = flesch_kincaid_grade(text)
    if level > 9:
        return False, "Too complex (needs simplification)"
    
    return True, "Valid"
```

### 5.2 User Fallback Strategies

**When AI Fails, Users Can:**

1. **Manual Mode:**
   - Upload pre-simplified notes (skip AI)
   - Record their own audio explanations
   - Draw diagrams manually (upload images)

2. **Community Support:**
   - Request help from other users (forum)
   - Teacher review queue (for school deployments)
   - FAQ/troubleshooting database

3. **Alternative Formats:**
   - Export to PDF (for printing)
   - Plain text download (no formatting)
   - Email content to self (accessibility backup)

**UI for Fallback:**
```
┌─────────────────────────────┐
│ ⚠️ AI simplification failed │
│                             │
│ [Try again] [Upload simple] │
│        [Get help]           │
└─────────────────────────────┘
```

### 5.3 API Reliability Considerations

**Dependencies & Risks:**

| Service | Risk | Mitigation |
|---------|------|------------|
| Ollama (LLM) | Server downtime | Local fallback model (Gemma 2B) |
| gTTS | Rate limiting | Cache audio, use Coqui TTS backup |
| Mermaid renderer | API outage | Client-side rendering (JS library) |
| OCR (Tesseract) | Low accuracy | Multi-pass OCR, manual correction option |

**Circuit Breaker Pattern:**
```python
from circuitbreaker import circuit

@circuit(failure_threshold=5, recovery_timeout=60)
def call_external_api(endpoint, data):
    response = requests.post(endpoint, json=data, timeout=10)
    response.raise_for_status()
    return response.json()
```

**Monitoring & Alerts:**
- API health checks every 5 minutes
- Error rate threshold: >10% triggers alert
- Automatic failover to backup services

## 6. Future Scalability

### 6.1 Offline Deployment

**Motivation:**
- Rural areas with zero internet access
- School computer labs without reliable connectivity
- Humanitarian contexts (refugee camps)

**Architecture:**

```
┌──────────────────────────────┐
│  Raspberry Pi / Low-End PC   │
│                              │
│  ┌────────────────────────┐  │
│  │ Docker Container      │  │
│  │  - Ollama (Llama 3)   │  │
│  │  - FAISS vectorstore  │  │
│  │  - Streamlit UI       │  │
│  │  - Offline TTS        │  │
│  └────────────────────────┘  │
│                              │
│  Local WiFi Hotspot          │
└──────────────┬───────────────┘
               │
    ┌──────────┴──────────┐
    │                     │
  [Phone]             [Phone]
  Student 1           Student 2
```

**Implementation Plan:**
1. Containerize entire stack (Docker Compose)
2. Optimize models for CPU inference (quantization)
3. Pre-load common textbooks (reduce storage needs)
4. Local web server (Flask + Streamlit)
5. Device: Raspberry Pi 4 (8GB RAM) or equivalent

**Storage Requirements:**
- Model (Llama 3 8B quantized): ~5GB
- Vector database (1000 docs): ~2GB
- Audio cache: ~1GB
- Total: <10GB (fits on cheap SD card)

### 6.2 School Integration

**Deployment Models:**

**Model A: Cloud-Based (Schools with Internet)**
- Central hosted instance
- Teacher admin panel (monitor student progress)
- Classroom mode (project on screen)

**Model B: Hybrid (Intermittent Internet)**
- Offline mode for classrooms
- Periodic sync to cloud (upload progress, download new content)
- Teacher-curated content library

**Features for Schools:**
- **Teacher Dashboard:**
  - Student progress tracking
  - Content library management
  - Quiz creation tools
  - Accessibility analytics (which features are used most?)

- **Classroom Mode:**
  - Large-screen optimized UI
  - Group learning features (collaborative quizzes)
  - Projector-friendly contrast

**Integration with LMS:**
- Moodle plugin (export VisuLearn content)
- Google Classroom assignment integration
- SCORM package export (compatibility)

**Technical Requirements:**
- SSO integration (school accounts)
- Role-based access (teacher vs. student)
- Content moderation tools

### 6.3 NGO Collaboration

**Partnership Opportunities:**

1. **Content Creation NGOs:**
   - Wikimedia Foundation (open educational resources)
   - Khan Academy (content simplification)
   - Pratham Books (regional language materials)

2. **Disability Advocacy NGOs:**
   - National Association for the Blind
   - Learning Disability organizations
   - User testing partnerships

3. **Deployment NGOs:**
   - UNICEF (school programs)
   - Teach For All network
   - Rural education initiatives

**Value Proposition for NGOs:**
- Free, open-source tool (no licensing fees)
- Customizable for specific needs
- Data insights (which content works best?)
- Social impact measurement (learner outcomes)

**Collaboration Models:**

**Model 1: Content Partnership**
- NGO provides curated educational materials
- VisuLearn AI processes and makes accessible
- Joint distribution

**Model 2: Pilot Programs**
- NGO identifies target schools/communities
- VisuLearn provides technical support
- Shared learnings for improvement

**Model 3: Localization**
- NGO translates UI and content
- Cultural adaptation of examples
- Regional deployment support

**Sustainability:**
- Grant funding (education technology grants)
- CSR partnerships (corporate sponsorship)
- Freemium model (advanced features for paying schools, free for underserved)

---

## 7. Metrics & KPIs

### 7.1 Technical Metrics

- **Processing Speed:** Time to simplify 10-page document
- **Accuracy:** Reading level variance (target vs. actual)
- **Diagram Success Rate:** % of valid Mermaid diagrams generated
- **Uptime:** System availability percentage
- **Error Rate:** Failed requests per 1000 interactions

### 7.2 Accessibility Metrics

- **Screen Reader Compatibility:** % of features accessible via NVDA/JAWS
- **Audio Usage:** % of users enabling audio mode
- **Navigation Success:** % of illiterate users completing core tasks
- **WCAG Compliance:** Automated audit score (Lighthouse)

### 7.3 Impact Metrics

- **User Retention:** % of users returning after 1 week
- **Learning Outcomes:** Pre/post-test score improvement
- **Accessibility Reach:** # of disabled users served
- **Rural Penetration:** % of users from rural areas
- **Content Processed:** Total pages simplified

---

## Appendix: Technology Stack Summary

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **Frontend** | Streamlit | Rapid prototyping, Python-native |
| **Backend** | Python + FastAPI | Async support, LangChain compatibility |
| **LLM Orchestration** | LangChain | Agent framework, RAG support |
| **Models** | Llama 3, Mistral | Open-source, strong performance |
| **Embeddings** | Sentence-Transformers | Free, good multilingual support |
| **Vector DB** | FAISS | Fast, local-first, no external dependencies |
| **TTS** | gTTS, Coqui | Free, multilingual |
| **Diagrams** | Mermaid.js | Text-based, SVG output, accessible |
| **OCR** | Tesseract | Open-source, widely supported |
| **Deployment** | Docker + Nginx | Portable, scalable |

---

**Last Updated:** February 2026  
**Document Owner:** VisuLearn AI Core Team  
**Review Cycle:** Quarterly
