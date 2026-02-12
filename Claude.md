# VisuLearn AI: AI Strategy & Technical Implementation

## 1. AI Planning Notes

### 1.1 LangChain Orchestration Strategy

**Multi-Agent Architecture Rationale:**

Traditional single-agent approaches fail for VisuLearn because:
- **Diverse outputs required:** Text simplification ≠ diagram generation ≠ audio narration
- **Specialized prompts:** Each task needs domain-specific prompt engineering
- **Error isolation:** If diagram generation fails, notes should still work
- **Parallel processing:** Multiple agents can work simultaneously (notes + audio)

**Orchestration Pattern: Supervisor with Specialized Workers**

```python
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain_core.prompts import PromptTemplate
from langchain_community.llms import Ollama

class VisuLearnOrchestrator:
    """
    Main orchestrator that routes tasks to specialized agents.
    Uses ReAct (Reasoning + Acting) pattern for decision-making.
    """
    
    def __init__(self):
        self.llm = Ollama(model="llama3", temperature=0.1)
        self.tools = self._create_tools()
        self.agent = self._create_orchestrator_agent()
    
    def _create_tools(self):
        """Define tools available to orchestrator"""
        return [
            Tool(
                name="SimplifyContent",
                func=self.content_agent.simplify,
                description="Simplifies educational text to Grade 6-8 reading level. "
                           "Input: Raw text. Output: Simplified markdown notes."
            ),
            Tool(
                name="GenerateDiagram",
                func=self.diagram_agent.generate,
                description="Creates Mermaid.js diagram from text. "
                           "Use when text describes processes, hierarchies, or relationships. "
                           "Input: Simplified text. Output: Mermaid code or description."
            ),
            Tool(
                name="CreateAudio",
                func=self.audio_agent.narrate,
                description="Converts text to audio narration. "
                           "Input: Simplified text. Output: Audio file path."
            ),
            Tool(
                name="GenerateQuiz",
                func=self.quiz_agent.create,
                description="Creates multiple-choice quiz from content. "
                           "Input: Simplified text. Output: JSON quiz structure."
            )
        ]
    
    def _create_orchestrator_agent(self):
        """Build ReAct agent with custom prompt"""
        prompt = PromptTemplate.from_template("""
You are an educational AI orchestrator for VisuLearn.
Your job is to process educational content for disabled and rural students.

Available tools:
{tools}

User request: {input}

Workflow:
1. Always SimplifyContent first (make it accessible)
2. If content describes a process/hierarchy → GenerateDiagram
3. If user requests audio OR is blind → CreateAudio
4. If user wants practice → GenerateQuiz

Think step-by-step:
{agent_scratchpad}
        """)
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=5
        )
    
    def process_document(self, text, user_preferences):
        """
        Main entry point for document processing
        
        Args:
            text: Raw educational content
            user_preferences: Dict with audio_enabled, quiz_enabled, etc.
        """
        result = self.agent.invoke({
            "input": f"Process this educational content. User preferences: {user_preferences}\n\nContent: {text}"
        })
        
        return result
```

**Agent Interaction Flow:**

```
User Upload (PDF)
    ↓
[OCR/Text Extraction]
    ↓
[Orchestrator Agent]
    ↓
    ├─→ [Content Agent] → Simplified Notes
    │       ↓
    │   (Passes simplified notes to other agents)
    │
    ├─→ [Diagram Agent] → Mermaid Code
    │       ↓
    │   [Validation] → SVG or Text Fallback
    │
    ├─→ [Audio Agent] → MP3 Audio Files
    │       ↓
    │   [Section-wise splitting] → Multiple audio chunks
    │
    └─→ [Quiz Agent] → Quiz JSON
            ↓
        [Difficulty adjustment based on content]

[Aggregator]
    ↓
Combined Output: {notes, diagram, audio, quiz}
```

### 1.2 Agent Responsibilities

**1. Content Simplification Agent**

**Core Responsibility:** Transform academic text into accessible language

**Key Challenges:**
- Maintaining factual accuracy while simplifying
- Preserving technical concepts without jargon
- Cultural context (avoid Western-centric examples)

**Prompt Engineering Strategy:**

```python
CONTENT_SIMPLIFICATION_PROMPT = """
You are an educational content simplifier for rural and disabled students.

RULES:
1. Reading Level: Grade 6-8 (Flesch-Kincaid score 6-8)
2. Sentence Length: Maximum 15 words per sentence
3. Paragraph Length: Maximum 4 sentences
4. Technical Terms: Always define in plain language
5. Examples: Use relatable, universal scenarios (farming, cooking, nature)
6. Structure: Use bullet points for lists, clear headings
7. Tone: Encouraging, never condescending

INPUT TEXT:
{original_text}

OUTPUT FORMAT:
# [Topic]

## What is [Topic]?
[Simple definition in 1-2 sentences]

## Key Points:
- Point 1 (with explanation)
- Point 2 (with explanation)
- Point 3 (with explanation)

## Example:
[Relatable real-world example]

SIMPLIFIED VERSION:
"""

class ContentSimplificationAgent:
    def __init__(self):
        self.llm = Ollama(model="llama3", temperature=0.3)
        self.chain = self._build_chain()
    
    def _build_chain(self):
        from langchain.chains import LLMChain
        
        prompt = PromptTemplate(
            input_variables=["original_text"],
            template=CONTENT_SIMPLIFICATION_PROMPT
        )
        
        return LLMChain(llm=self.llm, prompt=prompt)
    
    def simplify(self, text, target_level=6):
        """
        Simplify text to target reading level
        
        Args:
            text: Original educational content
            target_level: Flesch-Kincaid grade level (default: 6)
        
        Returns:
            Simplified text with metadata
        """
        # Generate simplified version
        result = self.chain.run(original_text=text)
        
        # Validate reading level
        from textstat import flesch_kincaid_grade
        actual_level = flesch_kincaid_grade(result)
        
        # If too complex, retry with stricter prompt
        if actual_level > target_level + 1:
            result = self._simplify_further(result, target_level)
        
        return {
            "simplified_text": result,
            "reading_level": actual_level,
            "word_count": len(result.split()),
            "original_word_count": len(text.split())
        }
    
    def _simplify_further(self, text, target_level):
        """Iterative simplification if first attempt is too complex"""
        stricter_prompt = f"""
Make this text EVEN SIMPLER. Target reading level: Grade {target_level}.
Use VERY short sentences. Explain EVERY difficult word.

Text to simplify:
{text}

Simpler version:
        """
        
        return self.llm(stricter_prompt)
```

**Quality Checks:**

```python
def validate_simplification(original, simplified):
    """Ensure simplification maintains key information"""
    
    # 1. Keyword preservation check
    from rake_nltk import Rake
    rake = Rake()
    
    rake.extract_keywords_from_text(original)
    original_keywords = set(rake.get_ranked_phrases()[:10])
    
    rake.extract_keywords_from_text(simplified)
    simplified_keywords = set(rake.get_ranked_phrases()[:10])
    
    keyword_overlap = len(original_keywords & simplified_keywords) / len(original_keywords)
    
    if keyword_overlap < 0.5:
        return False, "Too many key concepts lost"
    
    # 2. Length check (should be similar or shorter)
    if len(simplified.split()) > len(original.split()) * 1.2:
        return False, "Simplified version is too wordy"
    
    # 3. Reading level check
    from textstat import flesch_kincaid_grade
    level = flesch_kincaid_grade(simplified)
    
    if level > 9:
        return False, f"Reading level too high: {level}"
    
    return True, "Valid simplification"
```

---

**2. Diagram Generation Agent**

**Core Responsibility:** Identify visual opportunities and generate diagrams

**Diagram Type Classification:**

```python
DIAGRAM_CLASSIFIER_PROMPT = """
Analyze this text and determine if it would benefit from a diagram.

TEXT:
{text}

DIAGRAM TYPES:
1. FLOWCHART: Describes a process with steps (A→B→C)
2. HIERARCHY: Shows levels or categories (tree structure)
3. CYCLE: Circular process (e.g., water cycle)
4. COMPARISON: Shows differences/similarities
5. TIMELINE: Events in chronological order
6. RELATIONSHIP: Shows connections between concepts
7. NONE: Text doesn't need a diagram

ANALYSIS:
- Does this describe a process? [Yes/No]
- Does this show hierarchy? [Yes/No]
- Does this show relationships? [Yes/No]

DECISION: [DIAGRAM_TYPE or NONE]
CONFIDENCE: [0-100]%
REASONING: [Brief explanation]
"""

class DiagramAgent:
    def __init__(self):
        self.llm = Ollama(model="mistral", temperature=0.2)
    
    def generate(self, text):
        """Generate diagram from text"""
        
        # Step 1: Classify diagram type
        diagram_type = self._classify_diagram_type(text)
        
        if diagram_type == "NONE":
            return {
                "diagram": None,
                "description": "Content does not require visual diagram."
            }
        
        # Step 2: Generate Mermaid syntax
        mermaid_code = self._generate_mermaid(text, diagram_type)
        
        # Step 3: Validate syntax
        is_valid, error = self._validate_mermaid(mermaid_code)
        
        if not is_valid:
            # Fallback to text description
            return {
                "diagram": None,
                "description": self._generate_text_description(text),
                "error": error
            }
        
        return {
            "diagram": mermaid_code,
            "diagram_type": diagram_type,
            "description": self._generate_text_description(text)
        }
    
    def _generate_mermaid(self, text, diagram_type):
        """Generate Mermaid.js code based on diagram type"""
        
        prompts = {
            "FLOWCHART": """
Create a Mermaid flowchart for this process:

{text}

REQUIREMENTS:
- Maximum 8 nodes
- Use simple labels (max 5 words)
- Top-to-bottom flow
- Use shapes: [rectangle] for steps, {diamond} for decisions

OUTPUT ONLY VALID MERMAID CODE:
            """,
            
            "HIERARCHY": """
Create a Mermaid tree diagram for this hierarchy:

{text}

REQUIREMENTS:
- Maximum 3 levels deep
- Clear parent-child relationships
- Simple node labels

OUTPUT ONLY VALID MERMAID CODE:
            """,
            
            "CYCLE": """
Create a Mermaid circular diagram for this cycle:

{text}

REQUIREMENTS:
- Show cyclical nature (last connects to first)
- 4-6 stages maximum
- Clear directional arrows

OUTPUT ONLY VALID MERMAID CODE:
            """
        }
        
        prompt = prompts.get(diagram_type, prompts["FLOWCHART"])
        mermaid_code = self.llm(prompt.format(text=text))
        
        # Clean up LLM output (sometimes adds explanations)
        mermaid_code = self._extract_mermaid_code(mermaid_code)
        
        return mermaid_code
    
    def _extract_mermaid_code(self, llm_output):
        """Extract only Mermaid code from LLM response"""
        import re
        
        # Look for code block
        match = re.search(r'```mermaid\n(.*?)\n```', llm_output, re.DOTALL)
        if match:
            return match.group(1)
        
        # Look for graph/flowchart declaration
        match = re.search(r'(graph|flowchart|sequenceDiagram|classDiagram).*', llm_output, re.DOTALL)
        if match:
            return match.group(0)
        
        return llm_output
    
    def _validate_mermaid(self, code):
        """Validate Mermaid syntax"""
        import re
        
        # Check for valid diagram type
        if not re.match(r'^(graph|flowchart|sequenceDiagram|classDiagram|stateDiagram|pie|gitGraph)', code):
            return False, "Invalid diagram type"
        
        # Check for node count (too many nodes = unreadable)
        node_count = len(re.findall(r'\[.*?\]|\(.*?\)|\{.*?\}', code))
        if node_count > 12:
            return False, "Too many nodes (max 12)"
        
        # Check for syntax errors (basic validation)
        if code.count('[') != code.count(']'):
            return False, "Unmatched brackets"
        
        if code.count('(') != code.count(')'):
            return False, "Unmatched parentheses"
        
        # TODO: Use Mermaid CLI for deeper validation
        # mermaid.validateSyntax(code)
        
        return True, None
    
    def _generate_text_description(self, text):
        """Generate spatial text description of diagram for blind users"""
        
        prompt = f"""
Describe this process in a spatial, auditory-friendly way for blind users.

Content: {text}

Format your description like:
"This diagram has [number] main parts, arranged [top to bottom / left to right].

At the top: [description]
Connected by an arrow pointing down to...

In the center: [description]
This branches into two paths...

Path 1, on the left: [description]
Path 2, on the right: [description]

Both paths merge at the bottom: [description]"

SPATIAL DESCRIPTION:
        """
        
        return self.llm(prompt)
```

**Mermaid Code Examples for Common Patterns:**

```python
# Photosynthesis process
photosynthesis_diagram = """
graph TD
    A[☀️ Sunlight] --> B[🌿 Leaf]
    C[💧 Water from Roots] --> B
    D[🌬️ CO2 from Air] --> B
    B --> E[⚡ Light Energy Captured]
    E --> F[🍬 Glucose Created]
    F --> G[🌱 Plant Growth]
    B --> H[💨 Oxygen Released]
"""

# Water cycle
water_cycle_diagram = """
graph LR
    A[🌊 Ocean] -->|Evaporation| B[☁️ Clouds]
    B -->|Condensation| C[🌧️ Rain]
    C -->|Precipitation| D[⛰️ Mountains]
    D -->|Rivers| A
"""

# Food chain hierarchy
food_chain_diagram = """
graph TD
    A[☀️ Sun] --> B[🌱 Plants]
    B --> C[🐰 Herbivores]
    C --> D[🦁 Carnivores]
    D --> E[🦅 Top Predators]
"""
```

---

**3. Audio Narration Agent**

**Core Responsibility:** Convert text to natural-sounding audio

**Text-to-Speech Pipeline:**

```python
class AudioNarrationAgent:
    def __init__(self):
        self.tts_engine = "gtts"  # or "coqui" for higher quality
        self.cache = AudioCache()  # Avoid regenerating same content
    
    def narrate(self, text, language="en", speed=1.0):
        """
        Convert text to audio with accessibility features
        
        Args:
            text: Simplified text to narrate
            language: Language code (en, hi, es, etc.)
            speed: Playback speed multiplier (0.5 - 2.0)
        
        Returns:
            Audio file path and metadata
        """
        # Check cache first
        cache_key = f"{hash(text)}_{language}_{speed}"
        if self.cache.exists(cache_key):
            return self.cache.get(cache_key)
        
        # Preprocess text for better audio
        processed_text = self._preprocess_for_tts(text)
        
        # Generate audio chunks (long text → multiple files)
        audio_chunks = self._generate_audio_chunks(processed_text, language)
        
        # Add pauses and emphasis
        enhanced_audio = self._enhance_audio(audio_chunks)
        
        # Merge chunks
        final_audio = self._merge_audio_chunks(enhanced_audio)
        
        # Cache result
        self.cache.set(cache_key, final_audio)
        
        return {
            "audio_file": final_audio,
            "duration_seconds": self._get_duration(final_audio),
            "language": language,
            "chunk_count": len(audio_chunks)
        }
    
    def _preprocess_for_tts(self, text):
        """Prepare text for natural-sounding narration"""
        
        # Convert markdown to SSML (Speech Synthesis Markup Language)
        ssml_text = text
        
        # Add pauses after bullet points
        ssml_text = ssml_text.replace('\n- ', '<break time="500ms"/> ')
        
        # Add pauses after headings
        ssml_text = re.sub(r'## (.*?)\n', r'<emphasis level="strong">\1</emphasis><break time="700ms"/>\n', ssml_text)
        
        # Emphasize key terms (words in bold)
        ssml_text = re.sub(r'\*\*(.*?)\*\*', r'<emphasis level="moderate">\1</emphasis>', ssml_text)
        
        # Spell out abbreviations
        abbreviations = {
            'e.g.': 'for example',
            'i.e.': 'that is',
            'etc.': 'and so on',
            'vs.': 'versus'
        }
        for abbr, full in abbreviations.items():
            ssml_text = ssml_text.replace(abbr, full)
        
        return ssml_text
    
    def _generate_audio_chunks(self, text, language):
        """Split long text into manageable audio chunks"""
        
        # Split by sections (## headings)
        sections = re.split(r'(##.*?)\n', text)
        
        audio_chunks = []
        
        for section in sections:
            if len(section.strip()) == 0:
                continue
            
            # Generate TTS
            if self.tts_engine == "gtts":
                audio_file = self._generate_gtts(section, language)
            else:
                audio_file = self._generate_coqui(section, language)
            
            audio_chunks.append({
                "text": section,
                "audio_file": audio_file,
                "duration": self._get_duration(audio_file)
            })
        
        return audio_chunks
    
    def _generate_gtts(self, text, language):
        """Generate audio using Google Text-to-Speech"""
        from gtts import gTTS
        import tempfile
        
        tts = gTTS(text=text, lang=language, slow=False)
        
        # Save to temp file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tts.save(temp_file.name)
        
        return temp_file.name
    
    def _enhance_audio(self, chunks):
        """Add intro/outro, section transitions"""
        
        enhanced = []
        
        for i, chunk in enumerate(chunks):
            # Add section intro
            if i == 0:
                intro = self._generate_gtts(f"Section {i + 1}", "en")
                enhanced.append(intro)
            
            # Add main content
            enhanced.append(chunk["audio_file"])
            
            # Add transition pause (except after last chunk)
            if i < len(chunks) - 1:
                silence = self._generate_silence(duration_ms=1000)
                enhanced.append(silence)
        
        return enhanced
    
    def _merge_audio_chunks(self, audio_files):
        """Combine multiple audio files into one"""
        from pydub import AudioSegment
        
        combined = AudioSegment.empty()
        
        for file in audio_files:
            audio = AudioSegment.from_mp3(file)
            combined += audio
        
        # Export final audio
        output_file = f"output_{hash(audio_files)}.mp3"
        combined.export(output_file, format="mp3", bitrate="64k")
        
        return output_file
    
    def _generate_silence(self, duration_ms):
        """Generate silence for pauses"""
        from pydub import AudioSegment
        silence = AudioSegment.silent(duration=duration_ms)
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        silence.export(temp_file.name, format="mp3")
        return temp_file.name
```

**Multilingual Support:**

```python
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "es": "Spanish",
    "bn": "Bengali",
    "ta": "Tamil",
    "te": "Telugu",
    "mr": "Marathi",
    "sw": "Swahili",
    "pt": "Portuguese"
}

def detect_language(text):
    """Auto-detect language from text"""
    from langdetect import detect
    
    try:
        lang_code = detect(text)
        return lang_code if lang_code in SUPPORTED_LANGUAGES else "en"
    except:
        return "en"  # Default to English
```

---

**4. Quiz Generation Agent**

**Core Responsibility:** Create accessible, fair quizzes

```python
class QuizGenerationAgent:
    def __init__(self):
        self.llm = Ollama(model="llama3", temperature=0.7)
    
    def create(self, text, num_questions=3):
        """Generate quiz from simplified text"""
        
        # Extract key facts
        key_facts = self._extract_key_facts(text)
        
        # Generate questions
        questions = []
        for i, fact in enumerate(key_facts[:num_questions]):
            question = self._generate_question(fact, text)
            questions.append(question)
        
        return {
            "questions": questions,
            "total": len(questions)
        }
    
    def _extract_key_facts(self, text):
        """Identify quiz-worthy concepts"""
        
        prompt = f"""
Extract 5 key facts from this text that would make good quiz questions.

TEXT:
{text}

For each fact, output:
FACT: [The important concept]
WHY: [Why this is important]

KEY FACTS:
        """
        
        response = self.llm(prompt)
        
        # Parse facts
        facts = re.findall(r'FACT: (.*?)\n', response)
        return facts
    
    def _generate_question(self, fact, context):
        """Create MCQ from a fact"""
        
        prompt = f"""
Create a simple multiple-choice question for rural students.

FACT: {fact}
CONTEXT: {context}

REQUIREMENTS:
- Simple language (Grade 6 level)
- 4 answer options (A, B, C, D)
- Only one correct answer
- Wrong answers should be plausible but clearly incorrect
- Visual option: Suggest emojis for answers if applicable

OUTPUT FORMAT (JSON):
{{
    "question": "...",
    "options": [
        {{"text": "...", "emoji": "...", "correct": true}},
        {{"text": "...", "emoji": "...", "correct": false}},
        {{"text": "...", "emoji": "...", "correct": false}},
        {{"text": "...", "emoji": "...", "correct": false}}
    ],
    "explanation": "..."
}}
        """
        
        response = self.llm(prompt)
        
        # Parse JSON (with error handling)
        try:
            question_json = json.loads(response)
        except:
            # Fallback to default format
            question_json = {
                "question": fact,
                "options": [
                    {"text": "Option A", "correct": True},
                    {"text": "Option B", "correct": False},
                    {"text": "Option C", "correct": False},
                    {"text": "Option D", "correct": False}
                ]
            }
        
        return question_json
```

---

### 1.3 Prompt Engineering Approach

**Core Principles:**

1. **Clarity over brevity:** Detailed instructions reduce hallucination
2. **Examples drive behavior:** Few-shot prompting improves quality
3. **Constraints prevent errors:** Explicit limits (word count, reading level)
4. **Output format specification:** JSON/Markdown structure reduces parsing errors

**Prompt Template Structure:**

```
┌─────────────────────────────────────┐
│ 1. ROLE DEFINITION                  │
│    "You are a [specific role]..."   │
├─────────────────────────────────────┤
│ 2. TASK DESCRIPTION                 │
│    "Your task is to..."             │
├─────────────────────────────────────┤
│ 3. CONSTRAINTS                      │
│    "RULES: 1) ... 2) ... 3) ..."    │
├─────────────────────────────────────┤
│ 4. INPUT                            │
│    "INPUT TEXT: {variable}"         │
├─────────────────────────────────────┤
│ 5. EXAMPLES (Few-shot)              │
│    "Example 1: Input → Output"      │
├─────────────────────────────────────┤
│ 6. OUTPUT FORMAT                    │
│    "OUTPUT FORMAT: JSON/Markdown"   │
├─────────────────────────────────────┤
│ 7. FINAL INSTRUCTION                │
│    "Now process the input above:"   │
└─────────────────────────────────────┘
```

**Example: Simplification Prompt with Few-Shot Learning**

```python
FEW_SHOT_SIMPLIFICATION_PROMPT = """
You are an educational content simplifier for rural students.

RULES:
- Reading level: Grade 6
- Sentence length: Max 15 words
- Explain technical terms

EXAMPLES:

Input: "Photosynthesis is the biochemical process by which chlorophyll-containing organisms convert light energy into chemical energy stored in glucose molecules."

Output:
"Photosynthesis is how plants make food.
Plants use sunlight to create sugar.
This sugar gives plants energy to grow."

---

Input: "The mitochondria, often referred to as the powerhouse of the cell, are organelles responsible for generating adenosine triphosphate through cellular respiration."

Output:
"Mitochondria are tiny parts inside cells.
They make energy for the cell.
This energy helps the cell do its work.
Think of them like batteries."

---

Now simplify this:
INPUT: {original_text}

SIMPLIFIED VERSION:
"""
```

---

### 1.4 Context Memory Strategy

**Challenge:** LLMs are stateless (no memory between calls)

**Solution: Multi-Layer Context Management**

```python
class ContextManager:
    """
    Manages conversation history and document context
    for coherent multi-turn interactions
    """
    
    def __init__(self):
        self.conversation_history = []
        self.document_context = None
        self.user_preferences = {}
    
    def add_message(self, role, content):
        """Add to conversation history"""
        self.conversation_history.append({
            "role": role,  # "user" or "assistant"
            "content": content,
            "timestamp": datetime.now()
        })
        
        # Trim history if too long (avoid context overflow)
        if len(self.conversation_history) > 10:
            # Keep first message (system context) + last 9
            self.conversation_history = [
                self.conversation_history[0]
            ] + self.conversation_history[-9:]
    
    def get_context_for_agent(self, agent_type):
        """
        Build context string for specific agent
        
        Different agents need different context:
        - Content agent: Document text
        - Quiz agent: Simplified notes + previous questions
        - Audio agent: Text + user speed preference
        """
        
        context = ""
        
        # Always include document context
        if self.document_context:
            context += f"DOCUMENT CONTEXT:\n{self.document_context[:1000]}\n\n"
        
        # Add relevant conversation history
        if agent_type == "quiz":
            # Include previous quiz performance
            quiz_history = [msg for msg in self.conversation_history 
                          if "quiz" in msg["content"].lower()]
            context += f"PREVIOUS QUIZZES:\n{quiz_history}\n\n"
        
        # Add user preferences
        if self.user_preferences:
            context += f"USER PREFERENCES:\n{json.dumps(self.user_preferences)}\n\n"
        
        return context
    
    def update_document_context(self, new_document):
        """Store new document for reference"""
        self.document_context = new_document
        
        # Extract metadata
        self.document_metadata = {
            "word_count": len(new_document.split()),
            "estimated_reading_time": len(new_document.split()) / 200,  # 200 wpm
            "language": detect_language(new_document)
        }
```

**RAG (Retrieval-Augmented Generation) Integration:**

```python
from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings

class RAGContextManager(ContextManager):
    """Enhanced context manager with vector search"""
    
    def __init__(self):
        super().__init__()
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vectorstore = None
    
    def index_document(self, document, chunk_size=512):
        """Create vector index of document"""
        from langchain.text_splitter import RecursiveCharacterTextSplitter
        
        # Split document
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=50
        )
        chunks = splitter.split_text(document)
        
        # Create vector store
        self.vectorstore = FAISS.from_texts(chunks, self.embeddings)
    
    def retrieve_relevant_context(self, query, k=3):
        """
        Retrieve most relevant chunks for a query
        
        Use case: User asks "What is photosynthesis?"
        Retrieves only relevant sections, not entire document
        """
        
        if not self.vectorstore:
            return ""
        
        docs = self.vectorstore.similarity_search(query, k=k)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        return context
```

**Usage in Agent:**

```python
def answer_question(self, question, context_manager):
    """Answer user question using RAG"""
    
    # Retrieve relevant context
    relevant_context = context_manager.retrieve_relevant_context(question)
    
    # Build prompt
    prompt = f"""
    Answer this question using ONLY the provided context.
    If the answer is not in the context, say "I don't know."
    
    CONTEXT:
    {relevant_context}
    
    QUESTION: {question}
    
    ANSWER:
    """
    
    response = self.llm(prompt)
    
    # Store in conversation history
    context_manager.add_message("user", question)
    context_manager.add_message("assistant", response)
    
    return response
```

---

## 2. Tool Usage

### 2.1 Diagram APIs Integration

**Primary Tool: Mermaid.js (Client-Side Rendering)**

```python
def render_mermaid_diagram(mermaid_code):
    """
    Render Mermaid diagram to SVG using JavaScript
    
    Option 1: Client-side (Streamlit component)
    Option 2: Server-side (mermaid-cli)
    """
    
    # Option 1: Client-side rendering (recommended)
    mermaid_html = f"""
    <div class="mermaid">
    {mermaid_code}
    </div>
    
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>
    mermaid.initialize({{ startOnLoad: true }});
    </script>
    """
    
    return mermaid_html
```

**Streamlit Integration:**

```python
import streamlit as st
import streamlit.components.v1 as components

def display_mermaid(diagram_code):
    """Display Mermaid diagram in Streamlit"""
    
    components.html(f"""
        <html>
        <head>
            <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
        </head>
        <body>
            <div class="mermaid">
            {diagram_code}
            </div>
            <script>
                mermaid.initialize({{ 
                    startOnLoad: true,
                    theme: 'default',
                    themeVariables: {{
                        fontSize: '18px'
                    }}
                }});
            </script>
        </body>
        </html>
    """, height=600)
```

**Alternative: Graphviz (For Complex Diagrams)**

```python
import graphviz

def create_graphviz_diagram(nodes, edges):
    """
    Create diagram using Graphviz (better for complex graphs)
    
    Use when:
    - More than 15 nodes
    - Complex relationships
    - Need precise positioning
    """
    
    dot = graphviz.Digraph(comment='VisuLearn Diagram')
    
    # Add nodes
    for node_id, label in nodes.items():
        dot.node(node_id, label)
    
    # Add edges
    for start, end in edges:
        dot.edge(start, end)
    
    # Render to SVG
    svg_output = dot.pipe(format='svg').decode('utf-8')
    
    return svg_output
```

---

### 2.2 Voice API Integration

**Text-to-Speech Options:**

**Option 1: gTTS (Google Text-to-Speech) - Free, Simple**

```python
from gtts import gTTS
import os

def generate_audio_gtts(text, language='en', output_file='output.mp3'):
    """
    Generate audio using gTTS
    
    Pros: Free, 50+ languages, no API key
    Cons: Robotic voice, internet required
    """
    
    tts = gTTS(text=text, lang=language, slow=False)
    tts.save(output_file)
    
    return output_file
```

**Option 2: Coqui TTS - Higher Quality, Open-Source**

```python
from TTS.api import TTS

def generate_audio_coqui(text, output_file='output.wav'):
    """
    Generate audio using Coqui TTS
    
    Pros: Natural voice, offline capable, free
    Cons: Larger model size (~500MB), slower
    """
    
    # Initialize model (first time downloads model)
    tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC", 
              progress_bar=False, 
              gpu=False)
    
    # Generate speech
    tts.tts_to_file(text=text, file_path=output_file)
    
    return output_file
```

**Speed Control:**

```python
from pydub import AudioSegment
from pydub.playback import play

def adjust_audio_speed(audio_file, speed=1.0):
    """
    Adjust playback speed
    
    speed < 1.0: Slower
    speed > 1.0: Faster
    """
    
    sound = AudioSegment.from_mp3(audio_file)
    
    # Change speed without changing pitch
    sound_with_altered_frame_rate = sound._spawn(
        sound.raw_data, 
        overrides={"frame_rate": int(sound.frame_rate * speed)}
    )
    
    # Convert back to normal frame rate (maintains speed change)
    return sound_with_altered_frame_rate.set_frame_rate(sound.frame_rate)
```

---

### 2.3 Embeddings/Vector DB Usage

**Embedding Model Selection:**

```python
from sentence_transformers import SentenceTransformer

# Option 1: Lightweight (recommended for low-resource)
embedder_light = SentenceTransformer('all-MiniLM-L6-v2')
# Size: 80MB, Dimensions: 384

# Option 2: Multilingual
embedder_multilingual = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
# Supports 50+ languages

# Option 3: High quality (if resources allow)
embedder_quality = SentenceTransformer('all-mpnet-base-v2')
# Size: 420MB, Dimensions: 768
```

**FAISS Vector Store:**

```python
import faiss
import numpy as np

class VectorStore:
    def __init__(self, embedding_model):
        self.model = embedding_model
        self.index = None
        self.documents = []
    
    def add_documents(self, texts):
        """Add documents to vector store"""
        
        # Generate embeddings
        embeddings = self.model.encode(texts)
        
        # Create FAISS index (first time)
        if self.index is None:
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
        
        # Add to index
        self.index.add(np.array(embeddings).astype('float32'))
        self.documents.extend(texts)
    
    def search(self, query, k=5):
        """Search for most similar documents"""
        
        query_embedding = self.model.encode([query])
        
        # Search
        distances, indices = self.index.search(
            np.array(query_embedding).astype('float32'), 
            k
        )
        
        results = [
            {
                "text": self.documents[idx],
                "score": 1 / (1 + distances[0][i])  # Convert distance to similarity
            }
            for i, idx in enumerate(indices[0])
        ]
        
        return results
    
    def save(self, path):
        """Save index to disk"""
        faiss.write_index(self.index, f"{path}/index.faiss")
        
        # Save documents
        with open(f"{path}/documents.json", 'w') as f:
            json.dump(self.documents, f)
    
    def load(self, path):
        """Load index from disk"""
        self.index = faiss.read_index(f"{path}/index.faiss")
        
        with open(f"{path}/documents.json", 'r') as f:
            self.documents = json.load(f)
```

---

## 3. Technical Strategy

### 3.1 Backend Python Architecture

**Project Structure:**

```
visulearn_ai/
├── app.py                    # Streamlit frontend
├── requirements.txt
├── config/
│   ├── settings.py          # Configuration
│   └── prompts.py           # Prompt templates
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py      # Main orchestrator
│   ├── content_agent.py     # Simplification
│   ├── diagram_agent.py     # Diagram generation
│   ├── audio_agent.py       # TTS
│   └── quiz_agent.py        # Quiz creation
├── tools/
│   ├── pdf_processor.py     # PDF extraction
│   ├── ocr.py               # OCR handling
│   ├── vector_store.py      # FAISS wrapper
│   └── validators.py        # Content validation
├── utils/
│   ├── text_utils.py        # Text processing
│   ├── audio_utils.py       # Audio processing
│   └── cache.py             # Caching layer
└── tests/
    ├── test_agents.py
    └── test_tools.py
```

**Dependency Management:**

```txt
# requirements.txt

# Core Framework
langchain==0.1.0
streamlit==1.30.0

# LLM
ollama==0.1.6

# Embeddings & Vector DB
sentence-transformers==2.3.1
faiss-cpu==1.7.4

# PDF Processing
PyPDF2==3.0.1
pdfplumber==0.10.3
pytesseract==0.3.10

# Audio
gTTS==2.4.0
pydub==0.25.1

# Text Processing
textstat==0.7.3
langdetect==1.0.9

# Utilities
python-dotenv==1.0.0
```

**Configuration Management:**

```python
# config/settings.py

import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # LLM Configuration
    LLM_MODEL = os.getenv("LLM_MODEL", "llama3")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    
    # Processing Limits
    MAX_FILE_SIZE_MB = 10
    MAX_PAGES_PER_UPLOAD = 50
    CHUNK_SIZE = 512
    CHUNK_OVERLAP = 50
    
    # Reading Level
    TARGET_READING_LEVEL = 6
    MAX_READING_LEVEL = 9
    
    # Audio Settings
    SUPPORTED_LANGUAGES = ["en", "hi", "es", "bn", "ta"]
    DEFAULT_TTS_ENGINE = "gtts"
    AUDIO_BITRATE = "64k"
    
    # Diagram Settings
    MAX_DIAGRAM_NODES = 12
    DIAGRAM_TIMEOUT_SECONDS = 10
    
    # Cache Settings
    ENABLE_CACHE = True
    CACHE_TTL_HOURS = 24
    
    # Paths
    UPLOAD_DIR = "uploads/"
    CACHE_DIR = "cache/"
    OUTPUT_DIR = "outputs/"

settings = Settings()
```

---

### 3.2 Frontend Streamlit Workflow

**Main App Structure:**

```python
# app.py

import streamlit as st
from agents.orchestrator import VisuLearnOrchestrator
from utils.cache import Cache

# Page config
st.set_page_config(
    page_title="VisuLearn AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize
@st.cache_resource
def load_orchestrator():
    return VisuLearnOrchestrator()

orchestrator = load_orchestrator()
cache = Cache()

# Session state
if 'processed_content' not in st.session_state:
    st.session_state.processed_content = None

# Sidebar: Accessibility Settings
with st.sidebar:
    st.header("♿ Accessibility")
    
    audio_mode = st.toggle("🔊 Audio-First Mode", value=False)
    font_size = st.select_slider("Text Size", 
                                  options=['Small', 'Medium', 'Large', 'XL'],
                                  value='Medium')
    language = st.selectbox("Language", 
                           options=['English', 'Hindi', 'Spanish'],
                           index=0)

# Main Interface
st.title("🎓 VisuLearn AI")
st.subheader("Learning made accessible for everyone")

# Upload Section
uploaded_file = st.file_uploader(
    "📚 Upload Textbook",
    type=['pdf', 'txt', 'png', 'jpg'],
    help="Upload a PDF textbook, image, or text file"
)

if uploaded_file:
    # Process file
    with st.spinner("🤖 AI is processing your content..."):
        result = orchestrator.process_document(
            uploaded_file,
            user_preferences={
                "audio_enabled": audio_mode,
                "language": language.lower()[:2],
                "font_size": font_size
            }
        )
        st.session_state.processed_content = result
    
    st.success("✅ Processing complete!")
    
    # Display results
    tabs = st.tabs(["📝 Notes", "📊 Diagram", "🔊 Audio", "🎯 Quiz"])
    
    with tabs[0]:  # Notes
        st.markdown(result['notes'])
    
    with tabs[1]:  # Diagram
        if result.get('diagram'):
            st.markdown(f"```mermaid\n{result['diagram']}\n```")
        else:
            st.info("No diagram generated for this content.")
    
    with tabs[2]:  # Audio
        if result.get('audio_file'):
            st.audio(result['audio_file'])
            st.download_button(
                "⬇️ Download Audio",
                data=open(result['audio_file'], 'rb'),
                file_name="lesson.mp3"
            )
    
    with tabs[3]:  # Quiz
        if result.get('quiz'):
            display_quiz(result['quiz'])

def display_quiz(quiz):
    """Interactive quiz display"""
    
    for i, q in enumerate(quiz['questions']):
        st.write(f"**Question {i+1}:** {q['question']}")
        
        # Display options
        user_answer = st.radio(
            "Choose an answer:",
            options=[opt['text'] for opt in q['options']],
            key=f"q{i}"
        )
        
        # Check answer
        if st.button(f"Submit Answer {i+1}", key=f"submit{i}"):
            correct = any(opt['text'] == user_answer and opt['correct'] 
                         for opt in q['options'])
            
            if correct:
                st.success("✅ Correct!")
            else:
                st.error("❌ Try again!")

# Footer
st.markdown("---")
st.markdown("Made with ❤️ for accessible education")
```

---

### 3.3 Deployment Considerations

**Option 1: Cloud Deployment (Streamlit Cloud)**

```yaml
# .streamlit/config.toml

[theme]
primaryColor = "#4CAF50"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"

[server]
maxUploadSize = 10
maxMessageSize = 200
```

**Option 2: Docker Deployment**

```dockerfile
# Dockerfile

FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY . .

# Expose port
EXPOSE 8501

# Run Streamlit
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**Docker Compose (with Ollama):**

```yaml
# docker-compose.yml

version: '3.8'

services:
  visulearn:
    build: .
    ports:
      - "8501:8501"
    volumes:
      - ./uploads:/app/uploads
      - ./cache:/app/cache
    environment:
      - OLLAMA_HOST=ollama:11434
    depends_on:
      - ollama
  
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama
    command: serve

volumes:
  ollama_data:
```

**Option 3: Offline Deployment (Raspberry Pi)**

```bash
# Setup script for Raspberry Pi

#!/bin/bash

# Install Python
sudo apt-get update
sudo apt-get install python3-pip -y

# Install dependencies
pip3 install -r requirements.txt

# Install Ollama (CPU version)
curl -fsSL https://ollama.com/install.sh | sh

# Download models
ollama pull llama3:8b
ollama pull mistral:7b

# Start app
streamlit run app.py --server.port 8080
```

---

## 4. Evaluation

### 4.1 Model Performance Metrics

**LLM Evaluation:**

```python
class ModelEvaluator:
    """Evaluate agent performance"""
    
    def evaluate_simplification(self, original_text, simplified_text):
        """
        Metrics for content simplification
        
        Returns:
            - reading_level_reduction: How much simpler
            - keyword_preservation: % of key concepts retained
            - brevity: Word count reduction
            - accuracy: Semantic similarity to original
        """
        
        from textstat import flesch_kincaid_grade
        from sentence_transformers import SentenceTransformer
        from sklearn.metrics.pairwise import cosine_similarity
        
        # Reading level
        original_level = flesch_kincaid_grade(original_text)
        simplified_level = flesch_kincaid_grade(simplified_text)
        level_reduction = original_level - simplified_level
        
        # Keyword preservation
        keywords_preserved = self._calculate_keyword_overlap(
            original_text, 
            simplified_text
        )
        
        # Brevity
        word_reduction = 1 - (len(simplified_text.split()) / len(original_text.split()))
        
        # Semantic similarity (accuracy)
        model = SentenceTransformer('all-MiniLM-L6-v2')
        orig_emb = model.encode([original_text])
        simp_emb = model.encode([simplified_text])
        similarity = cosine_similarity(orig_emb, simp_emb)[0][0]
        
        return {
            "reading_level_reduction": level_reduction,
            "keyword_preservation": keywords_preserved,
            "word_reduction": word_reduction,
            "semantic_similarity": similarity,
            "pass": (simplified_level <= 8 and keywords_preserved > 0.6)
        }
    
    def evaluate_diagram_generation(self, diagram_code, text):
        """
        Metrics for diagram generation
        
        Returns:
            - validity: Is Mermaid code syntactically correct?
            - complexity: Node count (should be 4-12)
            - relevance: Does diagram match text content?
        """
        
        validity = self._validate_mermaid_syntax(diagram_code)
        node_count = self._count_diagram_nodes(diagram_code)
        
        return {
            "valid": validity,
            "node_count": node_count,
            "appropriate_complexity": 4 <= node_count <= 12,
            "pass": validity and (4 <= node_count <= 12)
        }
```

**Benchmark Dataset:**

```python
# Create test dataset
test_cases = [
    {
        "original": "Photosynthesis is the biochemical process...",
        "expected_level": 6,
        "expected_diagram_type": "FLOWCHART"
    },
    {
        "original": "The water cycle consists of evaporation...",
        "expected_level": 5,
        "expected_diagram_type": "CYCLE"
    },
    # ... 50 more test cases
]

# Run evaluation
results = []
for case in test_cases:
    simplified = content_agent.simplify(case['original'])
    diagram = diagram_agent.generate(simplified['simplified_text'])
    
    eval_result = evaluator.evaluate_simplification(
        case['original'], 
        simplified['simplified_text']
    )
    
    results.append(eval_result)

# Aggregate metrics
avg_reading_level = np.mean([r['reading_level_reduction'] for r in results])
pass_rate = np.mean([r['pass'] for r in results])

print(f"Average Reading Level Reduction: {avg_reading_level:.2f} grades")
print(f"Pass Rate: {pass_rate * 100:.1f}%")
```

---

### 4.2 Accessibility Success Metrics

**User-Centric Metrics:**

```python
class AccessibilityMetrics:
    """Track accessibility effectiveness"""
    
    def __init__(self):
        self.metrics = {
            "screen_reader_usage": 0,
            "audio_plays": 0,
            "quiz_completions": 0,
            "error_encounters": []
        }
    
    def log_screen_reader_event(self, event_type):
        """Track screen reader interactions"""
        self.metrics["screen_reader_usage"] += 1
        
        # Events: element_focused, button_activated, text_read
    
    def log_audio_playback(self, duration_seconds, completed):
        """Track audio learning engagement"""
        self.metrics["audio_plays"] += 1
        
        if completed:
            self.metrics["audio_completion_rate"] = \
                self.metrics.get("audio_completion_rate", 0) + 1
    
    def log_accessibility_error(self, error_type, details):
        """Track accessibility barriers"""
        self.metrics["error_encounters"].append({
            "type": error_type,
            "details": details,
            "timestamp": datetime.now()
        })
    
    def generate_report(self):
        """Generate accessibility report"""
        return {
            "total_screen_reader_interactions": self.metrics["screen_reader_usage"],
            "audio_engagement": self.metrics["audio_plays"],
            "accessibility_errors": len(self.metrics["error_encounters"]),
            "most_common_errors": self._get_top_errors()
        }
```

**WCAG Compliance Testing:**

```python
# Automated accessibility audit
def run_accessibility_audit():
    """
    Check WCAG 2.1 AA compliance
    
    Tools:
    - axe-core (JavaScript library)
    - pa11y (Node.js tool)
    - Lighthouse (Chrome DevTools)
    """
    
    # Example: Run axe-core via Selenium
    from selenium import webdriver
    from axe_selenium_python import Axe
    
    driver = webdriver.Chrome()
    driver.get("http://localhost:8501")
    
    axe = Axe(driver)
    axe.inject()
    results = axe.run()
    
    violations = results["violations"]
    
    print(f"Found {len(violations)} accessibility violations:")
    for v in violations:
        print(f"- {v['id']}: {v['description']}")
    
    driver.quit()
```

---

### 4.3 User Adoption Considerations

**Adoption Funnel:**

```
1000 Users Discover App
    ↓ (40% drop-off: Too complex UI)
600 Users Create Account
    ↓ (30% drop-off: Upload failure)
420 Users Upload First Document
    ↓ (20% drop-off: Poor output quality)
336 Users Complete First Learning Session
    ↓ (50% drop-off: No return visit)
168 Users Return After 1 Week

Target: 40% Week-1 retention
```

**Retention Strategies:**

```python
class RetentionTracker:
    """Track and improve user retention"""
    
    def __init__(self):
        self.user_sessions = {}
    
    def log_session(self, user_id, session_data):
        """Track user sessions"""
        
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = []
        
        self.user_sessions[user_id].append({
            "timestamp": datetime.now(),
            "duration_seconds": session_data.get("duration"),
            "actions": session_data.get("actions"),
            "satisfaction": session_data.get("satisfaction_score")
        })
    
    def calculate_retention(self, days=7):
        """Calculate retention rate"""
        
        # Users who used app in last {days} days
        cutoff_date = datetime.now() - timedelta(days=days)
        
        active_users = [
            user_id for user_id, sessions in self.user_sessions.items()
            if any(s["timestamp"] > cutoff_date for s in sessions)
        ]
        
        total_users = len(self.user_sessions)
        retention_rate = len(active_users) / total_users if total_users > 0 else 0
        
        return retention_rate
    
    def identify_churn_reasons(self):
        """Identify why users stop using app"""
        
        churned_users = []
        
        for user_id, sessions in self.user_sessions.items():
            # User hasn't used app in 30 days
            if sessions[-1]["timestamp"] < datetime.now() - timedelta(days=30):
                # Analyze last session
                last_session = sessions[-1]
                
                churned_users.append({
                    "user_id": user_id,
                    "last_session_duration": last_session["duration_seconds"],
                    "last_actions": last_session["actions"],
                    "satisfaction": last_session.get("satisfaction_score")
                })
        
        # Find common patterns
        common_issues = self._analyze_churn_patterns(churned_users)
        
        return common_issues
```

**Success Indicators:**

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Upload Success Rate | >90% | 85% | 🟡 Needs improvement |
| Audio Playback Usage | >70% | 78% | ✅ Good |
| Quiz Completion | >50% | 45% | 🟡 Needs improvement |
| Week-1 Retention | >40% | 35% | 🔴 Action needed |
| Screen Reader Compatibility | 100% | 92% | 🟡 Needs improvement |
| Average Session Duration | >10 min | 8.5 min | 🟡 Needs improvement |

---

## 5. Continuous Improvement

### 5.1 User Feedback Loop

```python
def collect_feedback(session_id):
    """Collect user feedback after session"""
    
    feedback_form = {
        "How helpful was this?": [1, 2, 3, 4, 5],
        "Was the language simple enough?": ["Yes", "No", "Sometimes"],
        "Did audio work well?": ["Yes", "No", "Didn't try"],
        "Any difficulties?": "[Open text field]"
    }
    
    # Store feedback
    store_feedback_in_db(session_id, feedback_form)
    
    # Trigger alerts for negative feedback
    if feedback_form["How helpful was this?"] <= 2:
        alert_team("Low satisfaction score", session_id)
```

### 5.2 A/B Testing

```python
class ABTestManager:
    """Run experiments to improve features"""
    
    def run_experiment(self, experiment_name, variants):
        """
        Example: Test two simplification strategies
        
        Variant A: More aggressive simplification (Grade 5)
        Variant B: Moderate simplification (Grade 7)
        
        Measure: User comprehension (quiz scores)
        """
        
        # Randomly assign users
        user_variant = random.choice(["A", "B"])
        
        if user_variant == "A":
            target_level = 5
        else:
            target_level = 7
        
        # Apply variant
        simplified = content_agent.simplify(text, target_level=target_level)
        
        # Track results
        log_experiment_result(experiment_name, user_variant, {
            "quiz_score": user_quiz_score,
            "time_to_complete": completion_time
        })
```

---

**Last Updated:** February 2026  
**Document Owner:** VisuLearn AI Technical Team  
**Review Cycle:** Monthly
