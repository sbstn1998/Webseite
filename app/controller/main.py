from flask import Blueprint, render_template, Response, jsonify
from pathlib import Path
from services.detection_service import detection_service

# Blueprint für Index definieren
main = Blueprint('main', __name__)

# Standard-Route für Root-Pfad
@main.route('/')
def index():
    """
    Rendert die Startseite.
    """
    return render_template('index.html')    

@main.route('/video_feed')
def video_feed():
    """
    Route für den Video-Stream.
    
    Das HTML <img> Tag ruft diese URL auf. 
    Wir antworten nicht mit einer Datei, sondern mit einem endlosen Stream.
    """
    # Für Testzwecke geändert
    # url = current_app.config['CAMERA_URL']
    url = model_path = Path(__file__).parent.parent / 'test' / 'test2.mp4'

    # Ruft die generate_frames Funktion auf und gibt den MJPEG Stream zurück
    return Response(
        detection_service.generate_frames(url), 
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )

@main.route('/api/stats')
def stats():
    """
    API-Endpunkt für AJAX-Calls, um die Parkplatz-Zahlen live zu holen.
    """
    return jsonify(detection_service.get_stats())