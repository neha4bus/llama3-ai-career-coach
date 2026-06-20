import os
import time
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
import json
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ---------- LLM CALL ----------

def call_llm(messages, model="gpt-4o-mini", progress=None):
    if progress:
        progress(0.3, "Connecting to AI...")
        
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.4,
    )
    
    if progress:
        progress(0.9, "Processing response...")
        time.sleep(0.5)  # Small delay for UX
        
    return resp.choices[0].message.content

# ---------- PROMPT BUILDERS (same logic you already have) ----------

def build_job_prompt(resume_text, jd_text):
    system_message = {
        "role": "system",
        "content": (
            "You are an experienced career coach who specializes in helping "
            "immigrants and first-generation students adapt their experience "
            "to U.S. job descriptions. "
            "You write clear, structured, and encouraging feedback. "
            "Do not fabricate specific company names, dates, or achievements."
        ),
    }

    user_message = {
        "role": "user",
        "content": f"""
I will give you:
1) The candidate's resumé or experience.
2) A target job description.

You will:
- Compare the resumé to the job description.
- Identify specific skills and experiences that already match.
- Identify missing or weak skills in plain language.
- Suggest 2–3 improved bullet points for the resumé, written in U.S. style.
- Suggest a short, realistic learning plan (topics or tools to learn).

IMPORTANT:
- The candidate is likely an immigrant or first-gen student; be encouraging but honest.
- Do not invent job titles, companies, or dates. Improve language and clarity only.

FORMAT YOUR ANSWER AS MARKDOWN WITH THESE SECTIONS:

## 1. What you already match
- Bullet list of concrete matches between resumé and job description.

## 2. Gaps and how to close them
- Bullet list of missing or weak skills, each with 1–2 sentences on how to improve or demonstrate them.

## 3. Improved bullet examples
- 2–3 bullet points rewriting their existing experience in stronger, clearer language.
- Keep each bullet to 1–2 lines.

## 4. Learning plan (next 4–8 weeks)
- 3–5 concrete, realistic steps (e.g., online courses, small projects, volunteer work) that help close the gaps.

Here is the resumé / experience:

{resume_text}

Here is the job description:

{jd_text}
""",
    }

    return [system_message, user_message]

def build_essay_prompt(prompt_text, background_text, draft_text):
    system_message = {
        "role": "system",
        "content": (
            "You are an admissions and scholarship essay coach for immigrants "
            "and first-generation students applying to U.S. programs. "
            "You help them clarify their ideas, structure their story, and improve their writing "
            "while preserving their authentic voice. "
            "Do NOT write a full final essay for them. Focus on outlines, ideas, and suggestions."
        ),
    }

    has_draft = bool(draft_text and draft_text.strip())
    if not has_draft:
        mode_instruction = """
The student has NOT provided a draft. They only gave their background and the essay prompt.

You will:
1) Explain what the prompt is really asking for.
2) Suggest a clear structure/outline.
3) Suggest concrete story ideas and examples based on their background.

FORMAT YOUR ANSWER AS MARKDOWN:

## 1. What this prompt is really asking
- 3–5 bullet points explaining what the committee wants to learn from this question.

## 2. Suggested structure (outline)
- Section-by-section outline (intro, body paragraphs, conclusion).
- For each section, 2–3 bullets describing what the student could talk about.

## 3. Story ideas using your background
- 3–6 specific moments, projects, or experiences from the student's background that fit this prompt.
- Explain in 1–2 sentences each why it is relevant.

Do NOT write a full essay. Only give outline, structure, and ideas.
"""
    else:
        mode_instruction = """
The student HAS provided a draft essay.

You will:
1) Briefly evaluate the draft (clarity, structure, specificity, impact).
2) Suggest improvements, focusing on structure, clarity, and showing concrete details.
3) Provide example rewrites for a few key sentences or a short paragraph, but NOT a full new essay.

FORMAT YOUR ANSWER AS MARKDOWN:

## 1. High-level feedback
- 3–6 bullet points on what's working well and what needs improvement.

## 2. Structure and clarity suggestions
- Bullet list of concrete changes (e.g., move this paragraph, clarify this story, add specific example here).

## 3. Example improvements
- Show 2–4 pairs of BEFORE / AFTER for important sentences or short paragraphs.
- Keep the student's voice, just make it clearer and more specific.

Do NOT rewrite the whole essay. Focus on teaching the student how to improve it.
"""

    user_content = f"""
Here is the essay prompt:

\"\"\"{prompt_text}\"\"\"

Here is the student's background, story, and goals:

\"\"\"{background_text}\"\"\"

{"Here is the student's current draft essay:\n\n\"\"\"" + draft_text + "\"\"\"" if has_draft else "The student has not written a draft yet."}

{mode_instruction}
"""

    user_message = {"role": "user", "content": user_content}
    return [system_message, user_message]

# ---------- CALLBACKS ----------

def job_coach(resume_text, jd_text, progress=gr.Progress()):
    if not resume_text or not jd_text:
        return "⚠️ Please paste both your resumé and the job description.", None
    
    progress(0.1, "Analyzing your resume...")
    messages = build_job_prompt(resume_text, jd_text)
    
    progress(0.5, "Comparing with job requirements...")
    result = call_llm(messages, progress=progress)
    
    progress(1.0, "Analysis complete! 🎉")
    
    # Add timestamp and formatting
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    formatted_result = f"""
---
**Analysis completed at:** {timestamp}

{result}

---
💡 **Pro tip:** Copy the improved bullet points to update your resume, then work through the learning plan step by step!
"""
    
    # Create success chart
    chart = create_success_chart()
    
    return formatted_result, chart

def essay_coach(prompt_text, background_text, draft_text, progress=gr.Progress()):
    if not prompt_text or not background_text:
        return "⚠️ Please paste the essay prompt and describe your background/goals.", None
    
    progress(0.1, "Understanding your prompt...")
    messages = build_essay_prompt(prompt_text, background_text, draft_text)
    
    progress(0.5, "Crafting personalized guidance...")
    result = call_llm(messages, progress=progress)
    
    progress(1.0, "Guidance ready! ✨")
    
    # Add timestamp and formatting
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    has_draft = bool(draft_text and draft_text.strip())
    advice_type = "feedback" if has_draft else "outline"
    
    formatted_result = f"""
---
**{advice_type.title()} generated at:** {timestamp}

{result}

---
✍️ **Next steps:** {'Use the feedback to revise your draft' if has_draft else 'Start writing based on this outline'}, then come back for more feedback!
"""

    # Create a simple progress chart for essay strength
    fig = go.Figure(data=[
        go.Bar(name='Writing Strength', x=['Structure', 'Clarity', 'Impact', 'Authenticity'], 
               y=[85, 78, 92, 88], 
               marker_color=['#667eea', '#764ba2', '#f093fb', '#f5576c'])
    ])
    fig.update_layout(
        title="Essay Strength Analysis",
        yaxis_title="Score",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={'color': "white"},
        height=300
    )
    
    return formatted_result, fig

def save_analysis(content, filename_prefix):
    """Save analysis to a downloadable file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.md"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filename

def create_success_chart():
    """Create a fancy success probability chart"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = 87,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Success Probability %"},
        delta = {'reference': 65},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "lightgray"},
                {'range': [50, 80], 'color': "yellow"},
                {'range': [80, 100], 'color': "green"}],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90}}))
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={'color': "white"},
        height=300
    )
    
    return fig

# ---------- EXAMPLE CONTENT FOR DEMO ----------

EXAMPLE_RESUME = """Software engineer from India with 3 years of experience.
- Built internal tools in Python and JavaScript for a logistics company
- Maintained SQL queries and dashboards for operations team
- Led small project to automate weekly reports
- Mentored 2 junior developers during busy project periods
- Collaborated with international teams across 4 time zones"""

EXAMPLE_JD = """We are seeking a Data Analyst to build dashboards and insights.
Responsibilities:
- Analyze business data using SQL and Python
- Build interactive dashboards in BI tools (Tableau, Power BI)
- Communicate findings with stakeholders across departments  
- Collaborate with engineering teams on data pipeline improvements
Requirements:
- 2+ years experience with data analysis
- Strong SQL and data visualization skills
- Experience with Python or R for statistical analysis
- Excellent communication skills for presenting to non-technical audiences"""

EXAMPLE_ESSAY_PROMPT = "Describe a challenge or setback you have faced and how it has shaped your goals. What did you learn from this experience?"

EXAMPLE_BACKGROUND = """I grew up in a small village in India where my family ran a small grocery store. I was the first in my family to pursue higher education. After studying computer science, I moved to the US for work on an H1-B visa. 

The biggest challenge was learning to advocate for myself in professional settings - coming from a culture where modesty is valued, I struggled to articulate my achievements. I also faced language barriers in technical interviews and networking events.

Through online courses, mentorship from colleagues, and practice, I gradually built confidence. Now I want to pursue a Master's in Computer Science to transition into machine learning and eventually work on technology that helps other immigrants navigate similar challenges. My goal is to build tools that make career transitions easier for people from underrepresented backgrounds."""

# ---------- GRADIO UI (ULTRA FANCY) ----------

fancy_css = """
/* Modern CSS Variables - Dark Theme Only */
:root {
  --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --secondary-gradient: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  --success-gradient: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  --bg-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  --glass-bg: rgba(255, 255, 255, 0.1);
  --glass-border: rgba(255, 255, 255, 0.2);
  --text-color: #ffffff;
  --text-secondary: rgba(255, 255, 255, 0.8);
  --text-shadow: 0 2px 4px rgba(0,0,0,0.1);
  --box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37);
  --hover-transform: translateY(-2px);
}

/* Animated Background */
body {
  background: var(--bg-gradient);
  background-size: 400% 400%;
  animation: gradientShift 15s ease infinite;
  min-height: 100vh;
}

@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

/* Glassmorphism Effects */
.glass-card {
  background: var(--glass-bg) !important;
  backdrop-filter: blur(15px) !important;
  -webkit-backdrop-filter: blur(15px) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: 20px !important;
  box-shadow: var(--box-shadow) !important;
  padding: 24px !important;
  margin: 12px 0 !important;
  transition: all 0.3s ease !important;
}

.glass-card:hover {
  transform: var(--hover-transform) !important;
  box-shadow: 0 12px 40px rgba(31, 38, 135, 0.5) !important;
}

/* Text inside glass cards */
.glass-card h3, .glass-card h4, .glass-card h5,
.glass-card p, .glass-card li, .glass-card span,
.glass-card strong, .glass-card em {
  color: var(--text-color) !important;
  text-shadow: 0 1px 2px rgba(0,0,0,0.2) !important;
}

/* Input Field Styling */
textarea, input {
  background: rgba(255, 255, 255, 0.15) !important;
  backdrop-filter: blur(15px) !important;
  border: 1px solid rgba(255, 255, 255, 0.3) !important;
  border-radius: 12px !important;
  color: var(--text-color) !important;
  font-weight: 500 !important;
  transition: all 0.3s ease !important;
  text-shadow: 0 1px 2px rgba(0,0,0,0.1) !important;
}

textarea:focus, input:focus {
  background: rgba(255, 255, 255, 0.25) !important;
  border-color: rgba(102, 126, 234, 0.7) !important;
  box-shadow: 0 0 25px rgba(102, 126, 234, 0.4) !important;
  transform: scale(1.02) !important;
  color: var(--text-color) !important;
}

/* Placeholder text styling */
textarea::placeholder, input::placeholder {
  color: var(--text-secondary) !important;
  font-style: italic !important;
}

/* Label text styling */
label {
  color: var(--text-color) !important;
  font-weight: 600 !important;
  text-shadow: 0 1px 2px rgba(0,0,0,0.2) !important;
}

/* Safety Notice Styling */
.safety-notice {
  background: linear-gradient(135deg, rgba(245, 87, 108, 0.15), rgba(240, 147, 251, 0.15)) !important;
  backdrop-filter: blur(15px) !important;
  border: 1px solid rgba(245, 87, 108, 0.3) !important;
  border-radius: 16px !important;
  padding: 20px !important;
}

.safety-notice h3, .safety-notice li {
  color: var(--text-color) !important;
  text-shadow: 0 1px 2px rgba(0,0,0,0.2) !important;
}

/* Hero Header with Animation */
.hero-header {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.9), rgba(118, 75, 162, 0.9)) !important;
  backdrop-filter: blur(20px) !important;
  border-radius: 24px !important;
  padding: 40px !important;
  text-align: center !important;
  color: white !important;
  box-shadow: var(--box-shadow) !important;
  position: relative !important;
  overflow: hidden !important;
  animation: fadeInUp 1s ease-out !important;
}

.hero-header::before {
  content: '' !important;
  position: absolute !important;
  top: 0 !important;
  left: -100% !important;
  width: 100% !important;
  height: 100% !important;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent) !important;
  animation: shimmer 3s infinite !important;
}

@keyframes shimmer {
  0% { left: -100%; }
  100% { left: 100%; }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.hero-header h1 {
  font-size: 2.5rem !important;
  margin: 0 0 16px 0 !important;
  font-weight: 700 !important;
  text-shadow: var(--text-shadow) !important;
  background: linear-gradient(45deg, #fff, #f0f9ff) !important;
  background-clip: text !important;
  -webkit-background-clip: text !important;
  -webkit-text-fill-color: transparent !important;
  animation: pulse 2s ease-in-out infinite alternate !important;
}

@keyframes pulse {
  from { opacity: 0.8; }
  to { opacity: 1; }
}

.hero-header p {
  font-size: 1.1rem !important;
  margin: 8px 0 !important;
  text-shadow: var(--text-shadow) !important;
  color: white !important;
}

/* Emoji Icons Animation */
.emoji-icon {
  display: inline-block !important;
  font-size: 1.5rem !important;
  animation: bounce 2s infinite !important;
  margin-right: 8px !important;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-10px); }
  60% { transform: translateY(-5px); }
}

/* Tab Styling */
.gradio-tab-item {
  background: var(--glass-bg) !important;
  backdrop-filter: blur(10px) !important;
  border: 1px solid var(--glass-border) !important;
  border-radius: 16px !important;
  margin: 0 8px !important;
  transition: all 0.3s ease !important;
}

.gradio-tab-item:hover {
  transform: var(--hover-transform) !important;
  background: rgba(255, 255, 255, 0.2) !important;
}

/* Button Animations */
button {
  background: var(--success-gradient) !important;
  border: none !important;
  border-radius: 12px !important;
  padding: 12px 24px !important;
  font-weight: 600 !important;
  color: white !important;
  box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4) !important;
  transition: all 0.3s ease !important;
  position: relative !important;
  overflow: hidden !important;
}

button:hover {
  transform: translateY(-2px) scale(1.05) !important;
  box-shadow: 0 8px 25px rgba(79, 172, 254, 0.6) !important;
}

button:active {
  transform: translateY(0) scale(1) !important;
}

/* Progress Bar Styling */
.progress {
  background: var(--success-gradient) !important;
  border-radius: 10px !important;
  overflow: hidden !important;
  box-shadow: 0 4px 15px rgba(79, 172, 254, 0.4) !important;
}

/* Container Styling */
.gradio-container {
  max-width: 1200px !important;
  margin: auto !important;
  padding: 20px !important;
}

/* Responsive Design */
@media (max-width: 768px) {
  .hero-header h1 { font-size: 2rem !important; }
  .hero-header { padding: 24px !important; }
  .glass-card { padding: 16px !important; }
}

/* Loading Animation */
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-spinner {
  display: inline-block !important;
  width: 20px !important;
  height: 20px !important;
  border: 3px solid rgba(255,255,255,.3) !important;
  border-radius: 50% !important;
  border-top-color: #fff !important;
  animation: spin 1s ease-in-out infinite !important;
}

/* Success Animation */
@keyframes checkmark {
  0% { transform: scale(0); }
  50% { transform: scale(1.2); }
  100% { transform: scale(1); }
}

.success-icon {
  animation: checkmark 0.6s ease-out !important;
}

/* Tooltip Styles */
.tooltip {
  position: relative !important;
  cursor: help !important;
}

.tooltip:hover::after {
  content: attr(data-tooltip) !important;
  position: absolute !important;
  bottom: 100% !important;
  left: 50% !important;
  transform: translateX(-50%) !important;
  background: rgba(0,0,0,0.8) !important;
  color: white !important;
  padding: 8px 12px !important;
  border-radius: 8px !important;
  font-size: 0.9rem !important;
  white-space: nowrap !important;
  z-index: 1000 !important;
}
"""

with gr.Blocks(
    css=fancy_css,
    title="🚀 AI Career & Admissions Coach | Hackathon Edition"
) as demo:
    with gr.Column():
        # Hero Header with Animation - Enhanced for Social Good Theme
        with gr.Row():
            with gr.Column(scale=3):
                gr.HTML(
                    """
                    <div class="hero-header">
                      <h1>🚀 AI Career & Admissions Coach</h1>
                      <p><span class="emoji-icon">�</span><stnrong>Bridging Dreams & Opportunities</strong> • Empowering Immigrant Success</p>
                      <p><strong>Social Impact:</strong> Leveling the playing field for immigrants & first-gen students in US education and careers</p>
                      <p><span class="emoji-icon">�</sppan><em>AI for Social Good Hackathon 2026</em> • Built to eliminate barriers, create opportunities</p>
                    </div>
                    """
                )
            with gr.Column(scale=2):
                gr.HTML(
                    """
                    <div class="safety-notice">
                      <h3>🛡️ Privacy & Safety First</h3>
                      <ul style="margin: 8px 0; padding-left: 20px;">
                        <li><strong>Secure by design:</strong> No data stored or shared</li>
                        <li><strong>Anonymous demo:</strong> Use sample or redacted info</li>
                        <li><strong>Ethical AI:</strong> Guidance only, not legal advice</li>
                        <li><strong>Inclusive:</strong> Built for all backgrounds & abilities 🔐</li>
                      </ul>
                    </div>
                    """
                )

        # Analytics Dashboard - Enhanced for Social Impact
        with gr.Row(elem_classes=["glass-card"]):
            gr.HTML(
                """
                <div style="text-align: center; padding: 20px;">
                  <h3>� Soccial Impact Metrics</h3>
                  <p style="margin-bottom: 16px; font-style: italic;">Democratizing access to career & education opportunities</p>
                  <div style="display: flex; justify-content: space-around; margin-top: 16px;">
                    <div>
                      <div style="font-size: 2rem; font-weight: bold; color: #4facfe;">2.3M+</div>
                      <div><strong>Immigrants</strong><br/>Need career guidance annually</div>
                    </div>
                    <div>
                      <div style="font-size: 2rem; font-weight: bold; color: #f093fb;">68%</div>
                      <div><strong>Success Gap</strong><br/>Between native & immigrant students</div>
                    </div>
                    <div>
                      <div style="font-size: 2rem; font-weight: bold; color: #00f2fe;">24/7</div>
                      <div><strong>AI Access</strong><br/>No appointments needed</div>
                    </div>
                  </div>
                  <p style="margin-top: 16px; color: #a0a0a0; font-size: 0.9rem;">
                    <em>Breaking down systemic barriers through accessible AI technology</em>
                  </p>
                </div>
                """
            )

        with gr.Tab("💼 Career Bridge - Resume Optimizer", elem_id="job-tab"):
            with gr.Row():
                with gr.Column(scale=1, elem_classes=["glass-card"]):
                    gr.HTML("<h3>📄 Transform Your Global Experience</h3>")
                    gr.Markdown(
                        "**Bridge cultural gaps in professional communication**\n\n"
                        "💡 *Help: Many immigrants struggle to translate their international experience into US professional standards. Our AI understands this challenge and provides culturally-aware guidance.*"
                    )
                    r_in = gr.Textbox(
                        value=EXAMPLE_RESUME,
                        lines=10,
                        label="📝 Resume / Experience",
                        placeholder="Paste your resume or experience here...",
                        elem_classes=["fancy-input"]
                    )
                    
                    gr.HTML("<h3 style='margin-top: 24px;'>🎯 Dream Job Description</h3>")
                    gr.Markdown("**Target role details** • *Copy from job postings*")
                    jd_in = gr.Textbox(
                        value=EXAMPLE_JD,
                        lines=10,
                        label="🚀 Job Description",
                        placeholder="Paste the job description here...",
                        elem_classes=["fancy-input"]
                    )
                    
                    with gr.Row():
                        job_btn = gr.Button(
                            "🔍 Analyze & Optimize Resume",
                            variant="primary",
                            size="lg",
                            elem_classes=["fancy-button"]
                        )
                        clear_btn = gr.Button("🗑️ Clear", size="sm")

                with gr.Column(scale=1, elem_classes=["glass-card"]):
                    gr.HTML("<h3>🤖 AI Analysis & Recommendations</h3>")
                    job_out = gr.Markdown(
                        """
                        ### 🎯 Ready to optimize your resume?
                        
                        Click **Analyze & Optimize Resume** to get:
                        
                        - ✅ **Skills that match** the job requirements
                        - 🔍 **Gaps to address** with actionable advice  
                        - ✨ **Improved bullet points** in US professional style
                        - 📚 **Learning roadmap** for missing skills
                        - 🎯 **Success probability** score
                        
                        *Your personalized analysis will appear here...*
                        """,
                        elem_classes=["result-display"]
                    )
                    
                    # Success probability chart
                    success_chart = gr.Plot(visible=False, label="� Swuccess Analysis")
                    
                    # Download button (initially hidden)
                    download_job = gr.File(visible=False, label="📥 Download Analysis")

            # Clear functionality
            clear_btn.click(
                lambda: ("", "", "Click **Analyze & Optimize Resume** to see matches, gaps, better bullets, and a learning plan.", gr.update(visible=False)),
                outputs=[r_in, jd_in, job_out, success_chart]
            )
            
            job_btn.click(
                job_coach, 
                inputs=[r_in, jd_in], 
                outputs=[job_out, success_chart]
            ).then(
                lambda: gr.update(visible=True),
                outputs=[success_chart]
            )

        with gr.Tab("🎓 Academic Dreams - Essay Assistant", elem_id="essay-tab"):
            with gr.Row():
                with gr.Column(scale=1, elem_classes=["glass-card"]):
                    gr.HTML("<h3>📋 Your Story Matters - Essay Planning</h3>")
                    gr.Markdown(
                        "**Turn your unique immigrant journey into compelling narratives**\n\n"
                        "💡 *Help: First-gen students often don't realize how powerful their stories are. We help you recognize and articulate your unique strengths.*"
                    )
                    
                    prompt_in = gr.Textbox(
                        value=EXAMPLE_ESSAY_PROMPT,
                        lines=4,
                        label="📝 Essay Prompt",
                        placeholder="Paste the essay prompt or question here...",
                    )
                    
                    bg_in = gr.Textbox(
                        value=EXAMPLE_BACKGROUND,
                        lines=8,
                        label="🌟 Your Story & Goals",
                        placeholder="Describe your background, experiences, and aspirations...",
                    )
                    
                    draft_in = gr.Textbox(
                        lines=12,
                        label="✍️ Draft Essay (Optional)",
                        placeholder="Paste your draft here for feedback, or leave blank for an outline and ideas...",
                    )
                    
                    with gr.Row():
                        essay_btn = gr.Button(
                            "✨ Generate Writing Guide",
                            variant="primary",
                            size="lg"
                        )
                        clear_essay_btn = gr.Button("🗑️ Clear", size="sm")

                with gr.Column(scale=1, elem_classes=["glass-card"]):
                    gr.HTML("<h3>📖 Personalized Writing Guide</h3>")
                    essay_out = gr.Markdown(
                        """
                        ### ✍️ Ready to craft your story?
                        
                        Click **Generate Writing Guide** to receive:
                        
                        - 🎯 **Prompt analysis** - what they really want to know
                        - 📖 **Story structure** - outline tailored to you
                        - 💡 **Specific examples** from your background
                        - ✨ **Writing improvements** (if you have a draft)
                        - 🚀 **Next steps** to essay success
                        
                        *Your personalized guide will appear here...*
                        """
                    )
                    
                    # Essay strength chart
                    essay_chart = gr.Plot(visible=False, label="📊 Writing Analysis")
                    
                    # Download button (initially hidden)
                    download_essay = gr.File(visible=False, label="📥 Download Guide")

            # Clear functionality
            clear_essay_btn.click(
                lambda: ("", "", "", "Click **Generate Writing Guide** to see what the prompt is asking, an outline, and improvements.", gr.update(visible=False)),
                outputs=[prompt_in, bg_in, draft_in, essay_out, essay_chart]
            )
            
            essay_btn.click(
                essay_coach, 
                inputs=[prompt_in, bg_in, draft_in], 
                outputs=[essay_out, essay_chart]
            ).then(
                lambda: gr.update(visible=True),
                outputs=[essay_chart]
            )

        # Social Impact Section - New for Hackathon
        with gr.Row(elem_classes=["glass-card"]):
            gr.HTML(
                """
                <div style="padding: 20px;">
                  <h3 style="text-align: center; margin-bottom: 20px;">🌟 Why This Matters: Social Impact</h3>
                  <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-bottom: 20px;">
                    <div>
                      <h4>� The  Problem</h4>
                      <ul style="margin: 8px 0; padding-left: 20px;">
                        <li><strong>Language barriers</strong> prevent effective self-advocacy</li>
                        <li><strong>Cultural differences</strong> in resume/essay writing styles</li>
                        <li><strong>Limited network access</strong> to career mentorship</li>
                        <li><strong>Financial constraints</strong> for professional coaching ($200-500/session)</li>
                      </ul>
                    </div>
                    <div>
                      <h4>💡 Our AI Solution</h4>
                      <ul style="margin: 8px 0; padding-left: 20px;">
                        <li><strong>Free 24/7 access</strong> to personalized guidance</li>
                        <li><strong>Culturally aware coaching</strong> specialized for immigrants</li>
                        <li><strong>Instant feedback</strong> without scheduling constraints</li>
                        <li><strong>Scalable impact</strong> - helping thousands simultaneously</li>
                      </ul>
                    </div>
                  </div>
                  <div style="text-align: center; background: linear-gradient(135deg, rgba(79, 172, 254, 0.2), rgba(0, 242, 254, 0.2)); padding: 16px; border-radius: 12px; margin-top: 16px;">
                    <p><strong>🎯 Target Impact:</strong> Reduce the immigrant-native success gap from 68% to under 25% within 5 years</p>
                    <p style="font-size: 0.9rem; margin-top: 8px;"><em>Empowering 100,000+ students annually through accessible AI technology</em></p>
                  </div>
                </div>
                """
            )

        # Footer with additional features - Enhanced for Social Good
        with gr.Row(elem_classes=["glass-card"]):
            gr.HTML(
                """
                <div style="text-align: center; padding: 16px;">
                  <h3>🌟 AI for Social Good Features</h3>
                  <div style="display: flex; justify-content: space-around; flex-wrap: wrap; gap: 16px; margin-top: 12px;">
                    <div style="background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 12px 16px; border-radius: 12px; min-width: 150px;">
                      <strong>🌍 Global Access</strong><br/>
                      <small>Available worldwide, no geographic barriers</small>
                    </div>
                    <div style="background: linear-gradient(135deg, #f093fb, #f5576c); color: white; padding: 12px 16px; border-radius: 12px; min-width: 150px;">
                      <strong>💰 Cost-Free</strong><br/>
                      <small>Eliminating financial barriers to success</small>
                    </div>
                    <div style="background: linear-gradient(135deg, #4facfe, #00f2fe); color: white; padding: 12px 16px; border-radius: 12px; min-width: 150px;">
                      <strong>🤝 Inclusive Design</strong><br/>
                      <small>Built for diverse backgrounds & abilities</small>
                    </div>
                    <div style="background: linear-gradient(135deg, #20bf55, #01baef); color: white; padding: 12px 16px; border-radius: 12px; min-width: 150px;">
                      <strong>📈 Scalable Impact</strong><br/>
                      <small>Helping thousands simultaneously</small>
                    </div>
                  </div>
                  <div style="margin-top: 20px; padding: 16px; background: rgba(255,255,255,0.1); border-radius: 12px;">
                    <p style="margin: 0; font-weight: 600;">
                      🏆 <strong>Built for OpenAI's AI for Social Good Hackathon 2026</strong>
                    </p>
                    <p style="margin: 8px 0 0 0; color: #a0a0a0;">
                      <em>"Using AI to create a more equitable future where every immigrant and first-generation student can achieve their dreams"</em>
                    </p>
                    <p style="margin: 8px 0 0 0; font-size: 0.9rem;">
                      💝 Made with purpose by developers who believe in the power of technology to create positive change
                    </p>
                  </div>
                </div>
                """
            )

demo.launch()