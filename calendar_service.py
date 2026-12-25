"""Intégration : relie l'interface (membre 3) à Google Calendar (membre 1).
Sans credentials.json ni token.json : mode simulation (événements en mémoire)."""
import os
import auth
import calendar_api

REEL = os.path.exists(auth.CREDENTIALS_FILE) or os.path.exists(auth.TOKEN_FILE)
_simules = []

def list_events():
    if not REEL:
        return sorted(_simules, key=lambda e: (e["date"], e["time"]))
    return [{"id": e["id"], "title": e["titre"], "date": e["debut"][:10],
             "time": e["debut"][11:16] or "00:00"}
            for e in calendar_api.list_events(max_results=20)]

def create_event(title, date, time, duration_minutes=60):
    if REEL:
        heures = [e["debut"][11:16] for e in calendar_api.list_events(date, date, max_results=50)]
    else:
        heures = [e["time"] for e in _simules if e["date"] == date]
    if time in heures:
        return {"success": False, "message": "Un événement commence déjà à cette date et cette heure."}
    if REEL:
        calendar_api.create_event(title, date, time, duration_minutes)
    else:
        _simules.append({"title": title, "date": date, "time": time})
    return {"success": True, "message": "Événement ajouté avec succès !"}

def delete_event(index):
    evenements = list_events()
    if not 0 <= index < len(evenements):
        return False
    if REEL:
        auth.get_service().events().delete(calendarId="primary", eventId=evenements[index]["id"]).execute()
    else:
        _simules.remove(evenements[index])
    return True
