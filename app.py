import streamlit as st
import time
import uuid
from utils import get_response, generate_practice

# --- 1. SETTINGS & SYSTEM THEME ---
st.set_page_config(page_title="DSA_Instructor | Intelligence", page_icon="🧠", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700&family=JetBrains+Mono&display=swap');

    :root {
        --glass: rgba(255, 255, 255, 0.03);
        --glass-border: rgba(255, 255, 255, 0.1);
        --accent: linear-gradient(135deg, #3b82f6 0%, #a855f7 100%);
        --bg-dark: #030712;
    }

    .stApp {
        background: radial-gradient(circle at 50% -20%, #1e1b4b, var(--bg-dark));
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Professional Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(3, 7, 18, 0.7) !important;
        backdrop-filter: blur(25px);
        border-right: 1px solid var(--glass-border);
    }

    /* Floating Header */
    .premium-header {
        position: fixed;
        top: 0; left: 0; width: 100%;
        background: rgba(3, 7, 18, 0.5);
        backdrop-filter: blur(15px);
        padding: 1rem 3rem;
        z-index: 1000;
        border-bottom: 1px solid var(--glass-border);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* Chat Bubble Design */
    [data-testid="stChatMessage"] {
        background: var(--glass) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 12px !important;
        margin-bottom: 1rem !important;
        transition: 0.3s;
    }
    
    [data-testid="stChatMessage"]:hover {
        border-color: rgba(59, 130, 246, 0.4);
    }

    /* History Button Styling */
    .stButton>button {
        border-radius: 8px;
        background: var(--glass);
        border: 1px solid var(--glass-border);
        transition: 0.3s;
    }
    .stButton>button:hover {
        border-color: #3b82f6;
        background: rgba(59, 130, 246, 0.1);
    }

</style>
""", unsafe_allow_html=True)

# --- 2. THE COMPLETE DSA CURRICULUM ---
dsa_syllabus = {
    "Linear Data": ["Array", "Linked List", "Stack", "Queue", "Hash Table", "Pointer"],
    "Trees & Graphs": ["Tree", "Graph", "Heap", "Trie", "BST", "AVL", "Segment Tree"],
    "Advanced Algorithms": ["Binary Search", "Sorting", "Dynamic Programming", "Greedy", "Backtracking", "Dijkstra", "BFS", "DFS"],
    "Theory": ["Complexity", "Big O", "Time Complexity", "Space Complexity"]
}

# --- 3. STATE & HISTORY PERSISTENCE ---
if "sessions" not in st.session_state:
    st.session_state.sessions = {}  # Format: {session_id: {"topic": str, "chat": list, "history": list}}
if "current_sid" not in st.session_state:
    st.session_state.current_sid = str(uuid.uuid4())
if "chat" not in st.session_state:
    st.session_state.chat = []
if "history" not in st.session_state:
    st.session_state.history = []
if "current_topic" not in st.session_state:
    st.session_state.current_topic = "Array"

# --- 4. SIDEBAR: THE CONTROL CENTER ---
with st.sidebar:
    st.markdown("<h1 style='background: var(--accent); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-weight:800; font-size:1.8rem;'>DSA_Instructor</h1>", unsafe_allow_html=True)
    
    # Feature: History Archive
    st.markdown("### 🗄️ Saved Sessions")
    if not st.session_state.sessions:
        st.caption("No archived chats yet.")
    else:
        for sid, data in st.session_state.sessions.items():
            if st.button(f"📄 {data['topic']} ({sid[:4]})", key=sid, use_container_width=True):
                # Load Archive
                st.session_state.chat = data['chat']
                st.session_state.history = data['history']
                st.session_state.current_topic = data['topic']
                st.session_state.current_sid = sid
                st.rerun()

    st.divider()

    # Feature: Curriculum Path
    st.markdown("### 🎯 Learning Path")
    for category, topics in dsa_syllabus.items():
        with st.expander(category):
            for t in topics:
                if st.button(f"📘 {t}", key=f"btn_{t}", use_container_width=True):
                    # Save old session before switching
                    if st.session_state.chat:
                        st.session_state.sessions[st.session_state.current_sid] = {
                            "topic": st.session_state.current_topic,
                            "chat": st.session_state.chat,
                            "history": st.session_state.history
                        }
                    # Start New Topic
                    st.session_state.current_topic = t
                    st.session_state.chat = []
                    st.session_state.history = []
                    st.session_state.current_sid = str(uuid.uuid4())
                    st.rerun()

    if st.button("✨ NEW SESSION", use_container_width=True, type="primary"):
        st.session_state.chat = []
        st.session_state.history = []
        st.session_state.current_sid = str(uuid.uuid4())
        st.rerun()

# --- 5. MAIN INTERFACE ---
# Sticky Header
st.markdown(f"""
    <div class="premium-header">
        <div style="font-weight:600; letter-spacing:-0.5px; font-size:1rem;">
            <span style="opacity:0.4;">Modules /</span> {st.session_state.current_topic} 
            <span style="opacity:0.2; margin-left:10px; font-weight:300;">ID: {st.session_state.current_sid[:8]}</span>
        </div>
        <div style="color:#10b981; font-size:0.75rem; font-weight:700; display:flex; align-items:center;">
            <div style="height:8px; width:8px; background:#10b981; border-radius:50%; margin-right:8px; box-shadow:0 0 10px #10b981;"></div>
            SYSTEM_ACTIVE
        </div>
    </div>
""", unsafe_allow_html=True)

# Message Display
st.markdown("<div style='margin-top: 100px;'></div>", unsafe_allow_html=True)
for sender, msg in st.session_state.chat:
    role = "user" if sender == "You" else "assistant"
    with st.chat_message(role):
        st.markdown(msg)

# Input Box
if prompt := st.chat_input(f"Execute {st.session_state.current_topic} inquiry..."):
    
    # 1. User Message
    st.session_state.chat.append(("You", prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. AI Response
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_res = ""
        
        with st.status(f"Analyzing {st.session_state.current_topic} context...", expanded=False):
            response = get_response(prompt, st.session_state.history)

        for word in response.split(" "):
            full_res += word + " "
            time.sleep(0.01)
            placeholder.markdown(full_res + "▌")
        placeholder.markdown(full_res)

    # 3. Update States
    st.session_state.chat.append(("Bot", response))
    st.session_state.history.append({"role": "user", "content": prompt})
    st.session_state.history.append({"role": "assistant", "content": response})
    
    # 4. Auto-save current state to archive
    st.session_state.sessions[st.session_state.current_sid] = {
        "topic": st.session_state.current_topic,
        "chat": st.session_state.chat,
        "history": st.session_state.history
    }