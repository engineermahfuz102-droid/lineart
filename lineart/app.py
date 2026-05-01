import streamlit as st
import ollama
import re
import requests
import time

# ---------------------------
# Page Configuration
# ---------------------------
st.set_page_config(
    page_title="Ollama Motion",
    page_icon="🎬",
    layout="centered"
)

# ---------------------------
# Custom CSS
# ---------------------------
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stTextInput input {
        font-size: 20px;
    }
    .svg-container {
        display: flex;
        justify-content: center;
        align-items: center;
        background-color: #1a1c24;
        border-radius: 20px;
        padding: 20px;
        border: 1px solid #30363d;
        min-height: 400px;
        overflow: hidden;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.5; }
        100% { opacity: 1; }
    }
    .loading-text {
        animation: pulse 1.5s infinite;
        color: #60a5fa;
        font-family: monospace;
        text-align: center;
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------------
# Helper Functions
# ---------------------------

def check_ollama_status():
    """Check if Ollama service is running locally."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except Exception:
        return False

def extract_svg(text):
    """Extract the <svg>...</svg> from AI output."""
    match = re.search(r"<svg.*?</svg>", text, re.DOTALL)
    return match.group(0) if match else None

def generate_svg(prompt, model_name):
    """Generate animated SVG code from Ollama."""
    system_prompt = """
    You are an expert SVG animation engineer.

    Create advanced animated SVGs using:
    - <animate>, <animateTransform>
    - easing (keySplines)
    - indefinite looping
    - multiple objects interacting

    Add physics-like motion:
    - bouncing
    - gravity effect
    - rotation + translation
    - scaling effects

    Smooth timing: calcMode="spline"

    IMPORTANT:
    - Output ONLY valid SVG
    - No explanations
    - Start with <svg> and end with </svg>
    """
    response = ollama.generate(
        model=model_name,
        system=system_prompt,
        prompt=f"SVG Animation Code for: {prompt}",
        options={
            "num_predict": 200,
            "temperature": 0.1,
            "stop": ["</svg>"]
        }
    )
    return response["response"]

# ---------------------------
# UI
# ---------------------------

st.title("🎬 Ollama Motion")

# Model selector
model_name = st.selectbox(
    "Choose Model",
    ["llama3", "mistral", "codellama"]
)

# User input prompt
user_prompt = st.text_input("Describe your animation")

# Generate button
if st.button("Generate Animation"):
    if not check_ollama_status():
        st.error("⚠️ Ollama is not running. Start it with: ollama serve")
    else:
        with st.spinner("Generating animation..."):
            raw_output = generate_svg(user_prompt, model_name)
            svg_code = extract_svg(raw_output)

            if svg_code:
                st.session_state["svg"] = svg_code
            else:
                st.error("Failed to extract SVG.")

# ---------------------------
# Live Preview
# ---------------------------

if "svg" in st.session_state:
    st.markdown("### 🎬 Live Preview")
    st.components.v1.html(
        f"""
        <div class="svg-container">
            {st.session_state["svg"]}
        </div>
        """,
        height=450,
    )

    # ---------------------------
    # Download SVG
    # ---------------------------
    st.download_button(
        "⬇️ Download SVG",
        st.session_state["svg"],
        file_name="animation.svg",
        mime="image/svg+xml"
    )