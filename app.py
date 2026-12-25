
import streamlit as st
from datetime import date
from agent import agent
from calendar_service import list_events, create_event, delete_event, REEL


# =========================
# PAGE CONFIGURATION
# =========================

st.set_page_config(
    page_title="AI Schedule Agent",
    page_icon="📅",
    layout="wide"
)


# =========================
# CUSTOM CSS
# =========================

st.markdown("""
<style>

.stApp {
    background-color: #0f172a;
    color: #f8fafc;
}

section[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3, h4, p, label {
    color: #f8fafc;
}

.main-title {
    font-size: 34px;
    font-weight: bold;
    color: #60a5fa;
    margin-bottom: 5px;
}

.subtitle {
    color: #94a3b8;
    font-size: 15px;
}

div[data-testid="stMetric"] {
    background-color: #1e293b;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #334155;
}

div[data-testid="stMetric"] label {
    color: #cbd5e1 !important;
}

div[data-testid="stMetricValue"] {
    color: #60a5fa !important;
}

/* Chat input */

div[data-testid="stChatInput"] {
    background-color: #1e293b !important;
    border: 1px solid #475569 !important;
    border-radius: 12px !important;
}

div[data-testid="stChatInput"] textarea {
    background-color: #1e293b !important;
    color: #ffffff !important;
    caret-color: white !important;
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #cbd5e1 !important;
    opacity: 1 !important;
}

/* Text inputs and select boxes */

.stTextInput input,
.stSelectbox div[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    color: white !important;
    border-color: #475569 !important;
}

.stTextInput input::placeholder {
    color: #cbd5e1 !important;
}

/* Alerts: dark background with readable text */

div[data-testid="stAlert"],
div[data-testid="stAlert"] > div,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border-radius: 10px !important;
}

div[data-testid="stAlert"] {
    border: 1px solid #475569 !important;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span {
    color: #f8fafc !important;
}

/* Confirmation card: replace Streamlit's bright info panel */

.confirmation-card {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border: 1px solid #475569;
    border-radius: 12px;
    padding: 18px 20px;
    margin: 10px 0 16px 0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
}

.confirmation-card p,
.confirmation-card strong,
.confirmation-card span {
    color: #f8fafc !important;
}

/* Buttons */

.stButton button {
    background-color: #334155 !important;
    color: white !important;
    border: 1px solid #475569 !important;
    border-radius: 10px !important;
    font-weight: bold !important;
    padding: 10px 15px !important;
}

.stButton button:hover {
    background-color: #475569 !important;
    border-color: #64748b !important;
}

/* Delete button */

.stButton button[kind="primary"] {
    background-color: #dc2626 !important;
    color: white !important;
    border: 1px solid #b91c1c !important;
}

.stButton button[kind="primary"]:hover {
    background-color: #b91c1c !important;
    color: white !important;
    border-color: #991b1b !important;
}

/* Chat messages */

div[data-testid="stChatMessage"] {
    background-color: #1e293b;
    border-radius: 12px;
    padding: 12px;
    border: 1px solid #334155;
}

/* Dataframe */

div[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 10px;
}

/* Divider */

hr {
    border-color: #334155;
}

/* Footer */

.footer {
    text-align: center;
    color: #64748b;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# =========================
# SESSION STATE
# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_event" not in st.session_state:
    st.session_state.pending_event = None

if "requests_count" not in st.session_state:
    st.session_state.requests_count = 0


# =========================
# REQUEST PROCESSING (LLM + Function Calling)
# =========================

def process_request(prompt):
    st.session_state.requests_count += 1
    try:
        nom, args = agent(prompt)
        if nom == "list_events":
            events = [e for e in list_events() if e["date"] == args["date"]]
            if not events:
                return f"Aucun événement le {args['date']}."
            return "\n\n".join(f"📅 **{e['title']}** à {e['time']}" for e in events)
        if nom == "create_event":
            st.session_state.pending_event = {
                "title": args["title"], "date": args["date"], "time": args["time"],
                "duration": int(args.get("duration_minutes", 60))}
            return (f"Veuillez confirmer : **{args['title']}**, le {args['date']} "
                    f"à {args['time']} ({st.session_state.pending_event['duration']} min).")
        return args
    except Exception as erreur:
        return f"⚠️ Erreur : {erreur}"


# =========================
# HEADER
# =========================

st.markdown(
    '<div class="main-title">📅 AI Schedule Agent</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Votre assistant intelligent pour organiser votre emploi du temps.</div>',
    unsafe_allow_html=True
)

st.divider()
if not REEL:
    st.info("Mode simulation : credentials.json absent.")


# =========================
# DASHBOARD
# =========================

events = list_events()

today_events = [
    event for event in events
    if event["date"] == str(date.today())
]

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("📅 Événements aujourd'hui", len(today_events))

with col2:
    st.metric("📋 Total événements", len(events))

with col3:
    st.metric("💬 Vos demandes", st.session_state.requests_count)


st.divider()


# =========================
# CHAT INTERFACE
# =========================

st.subheader("💬 Assistant")

st.caption(
    "Écrivez votre demande en langage naturel."
)

# Display messages

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input

prompt = st.chat_input(
    "Exemple : Ajouter une réunion demain à 10h..."
)

if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    response = process_request(prompt)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    st.rerun()


# =========================
# CONFIRMATION
# =========================

if st.session_state.pending_event:

    st.divider()

    st.subheader("✅ Confirmation de l'événement")

    event = st.session_state.pending_event

    st.markdown(
        f"""
        <div class="confirmation-card">
            <p><strong>Titre :</strong> {event['title']}</p>
            <p><strong>Date :</strong> {event['date']}</p>
            <p><strong>Heure :</strong> {event['time']}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col_confirm, col_cancel = st.columns(2)

    with col_confirm:

        if st.button(
            "✅ Confirmer",
            use_container_width=True
        ):

            result = create_event(event["title"], event["date"], event["time"], event["duration"])

            if result["success"]:

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "✅ " + result["message"]
                })

            else:

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "⚠️ " + result["message"]
                })

            st.session_state.pending_event = None

            st.rerun()

    with col_cancel:

        if st.button(
            "❌ Annuler",
            use_container_width=True
        ):

            st.session_state.pending_event = None

            st.session_state.messages.append({
                "role": "assistant",
                "content": "❌ Opération annulée."
            })

            st.rerun()


# =========================
# EVENTS TABLE
# =========================

st.divider()

st.subheader("📋 Liste des événements")

events = list_events()

if events:

    for index, event in enumerate(events):

        st.markdown(
            f"""
            <div style="
                background-color:#1e293b;
                padding:15px;
                border-radius:10px;
                margin-bottom:10px;
                border:1px solid #334155;
            ">
                <strong style="color:#60a5fa;">
                    {event['title']}
                </strong>
                <br><br>
                📅 Date : {event['date']}
                <br>
                🕒 Heure : {event['time']}
            </div>
            """,
            unsafe_allow_html=True
        )

    # DELETE EVENT

    st.subheader("🗑️ Supprimer un événement")

    event_names = [
        f"{event['title']} - {event['date']} - {event['time']}"
        for event in events
    ]

    selected_event = st.selectbox(
        "Choisissez l'événement à supprimer :",
        event_names
    )

    if st.button(
        "🗑️ Supprimer l'événement",
        type="primary",
        use_container_width=True
    ):

        selected_index = event_names.index(selected_event)

        success = delete_event(selected_index)

        if success:
            st.success("Événement supprimé avec succès !")
            st.rerun()
        else:
            st.error("Impossible de supprimer cet événement.")

else:

    st.info("Aucun événement enregistré pour le moment.")


# =========================
# FOOTER
# =========================

st.divider()

st.markdown(
    '<div class="footer">AI Schedule Agent — Smart Planning Assistant</div>',
    unsafe_allow_html=True
)
