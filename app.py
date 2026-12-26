import html
from datetime import date

import streamlit as st
from agent import agent
from calendar_service import list_events, create_event, delete_event, REEL

st.set_page_config(page_title="Agenda IA", page_icon=":material/calendar_month:", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
.stApp, .stApp p, .stApp button, .stApp textarea, .stApp h1, .stApp h2 { font-family: 'Inter', system-ui, sans-serif; }
.block-container { max-width: 800px; padding-top: 5rem; }
header[data-testid="stHeader"] { border-bottom: 1px solid #e3e5e8; background: #fff; }
.stApp h1 { font-size: 1.7rem; font-weight: 600; letter-spacing: -.02em; }
.muted { color: #5f6368; font-size: .92rem; }
.hero { text-align: center; padding: 2rem 0 1.2rem; }
[data-testid^="stChatMessageAvatar"] { background: #e8f0fe; color: #1a73e8; }
[data-testid="stChatMessage"] { width: fit-content; max-width: 80%; padding: .7rem 1rem;
  border: 1px solid #e3e5e8; border-radius: 16px; background: #fff; animation: in .25s ease; }
[class*="st-key-user_"] [data-testid="stChatMessage"] { margin-left: auto; background: #e8f0fe; border-color: #e8f0fe; }
[class*="st-key-user_"] [data-testid^="stChatMessageAvatar"] { display: none; }
[class*="st-key-event_"], .st-key-confirm { box-shadow: 0 1px 3px rgba(60,64,67,.10); animation: in .25s ease; }
.date { color: #1a73e8; text-align: center; font-weight: 600; font-size: 1.4rem; line-height: 1.2; }
.date small { display: block; font-size: .7rem; text-transform: uppercase; color: #5f6368; }
@keyframes in { from { opacity: 0; transform: translateY(4px); } }
@media (max-width: 640px) { .block-container { padding: 4.5rem 1rem 6rem; } [data-testid="stChatMessage"] { max-width: 92%; } }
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



MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def envoyer(prompt):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.spinner("Analyse de votre demande…"):
        reponse = process_request(prompt)
    st.session_state.messages.append({"role": "assistant", "content": reponse})


def repondre(texte):
    st.session_state.messages.append({"role": "assistant", "content": texte})
    st.session_state.pending_event = None


def confirmer():
    e = st.session_state.pending_event
    try:
        r = create_event(e["title"], e["date"], e["time"], e["duration"])
        repondre(("✅ " if r["success"] else "⚠️ ") + r["message"])
    except Exception as erreur:
        repondre(f"⚠️ Erreur : {erreur}")


def page_assistant():
    saisie = st.chat_input("Ex. : Ajouter une réunion demain à 10h")
    accueil = st.empty()
    if not st.session_state.messages and not saisie:
        with accueil.container():
            st.markdown('<div class="hero"><h1>Comment puis-je vous aider ?</h1>'
                        '<p class="muted">Ajoutez ou consultez vos événements en langage naturel.</p></div>',
                        unsafe_allow_html=True)
            for texte in ("Qu'est-ce que j'ai de prévu demain ?", "Ajoute une réunion demain à 10h"):
                st.button(texte, on_click=envoyer, args=(texte,), width="stretch")
    if saisie:
        envoyer(saisie)
    for i, m in enumerate(st.session_state.messages):
        with st.container(key=f"{m['role']}_{i}"):
            with st.chat_message(m["role"], avatar=":material/calendar_month:" if m["role"] == "assistant" else None):
                st.markdown(m["content"])
    e = st.session_state.pending_event
    if e:
        with st.container(border=True, key="confirm"):
            st.markdown(f"**{e['title']}**")
            st.caption(f"{e['date']} · {e['time']} · {e['duration']} min")
            a, b = st.columns(2)
            a.button("Confirmer", type="primary", icon=":material/check:", on_click=confirmer, width="stretch")
            b.button("Annuler", on_click=repondre, args=("❌ Opération annulée.",), width="stretch")


def supprimer(index):
    try:
        ok = delete_event(index)
        st.toast("Événement supprimé" if ok else "Impossible de supprimer cet événement")
    except Exception as erreur:
        st.toast(f"Erreur : {erreur}")


def page_evenements():
    st.title("Événements")
    try:
        events = list_events()
    except Exception as erreur:
        st.error(f"Impossible de lire l'agenda : {erreur}")
        return
    aujourdhui = sum(e["date"] == str(date.today()) for e in events)
    st.markdown(f'<p class="muted">{aujourdhui} aujourd\'hui · {len(events)} au total · '
                f'{st.session_state.requests_count} demande(s) envoyée(s)</p>', unsafe_allow_html=True)
    if not events:
        st.info("Aucun événement enregistré pour le moment.", icon=":material/event_available:")
    for i, e in enumerate(events):
        jour = date.fromisoformat(e["date"])
        with st.container(border=True, key=f"event_{i}"):
            a, b, c = st.columns([1, 5, 1], vertical_alignment="center")
            a.markdown(f'<div class="date">{jour.day}<small>{MOIS[jour.month-1]} {jour.year}</small></div>',
                       unsafe_allow_html=True)
            b.markdown(f'<b>{html.escape(e["title"])}</b><br><span class="muted">{e["time"]}</span>',
                       unsafe_allow_html=True)
            with c.popover("", icon=":material/delete:"):
                st.button("Supprimer", key=f"del_{i}", type="primary", on_click=supprimer, args=(i,))


page = st.navigation([
    st.Page(page_assistant, title="Assistant", icon=":material/chat:", default=True),
    st.Page(page_evenements, title="Événements", icon=":material/event:", url_path="evenements"),
], position="top")
if not REEL:
    st.caption("Mode simulation : aucun événement n'est écrit dans Google Agenda.")
page.run()
