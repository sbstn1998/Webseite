import cv2
import subprocess
import numpy as np
import time
from pathlib import Path
from ultralytics import YOLO, RTDETR
from models.parking_model import ParkingData

class DetectionService:
    """
    Service-Klasse für die KI-Videoanalyse.
    
    Aufgaben:
    1. Laden des KI-Modells.
    2. Abgreifen des Video-Streams mittels FFmpeg.
    3. Durchführen der Objekterkennung auf den Frames.
    4. Zeichnen der Ergebnisse in das Bild.
    5. Bereitstellen des verarbeiteten Streams als MJPEG-Generator.
    """

    def __init__(self):
        # Parkplatzdaten-Model
        self.parking_data = ParkingData()

        # Klassen-Mapping
        self.class_mapping = {
            # Für Modell RTDETR 
            'belegter parkplatz': 'occupied', 
            'freier parkplatz': 'free',     

            # Fallback
            'occupied': 'occupied',
            'belegt': 'occupied',
            'car': 'occupied',
            'vehicle': 'occupied',
            'free': 'free',
            'frei': 'free',
            'empty': 'free',
            'available': 'free'
        }

        # Farben definieren (BGR Format für OpenCV)
        self.color_occupied = (0, 0, 255)    # Rot
        self.color_free = (0, 255, 0)        # Grün
        self.color_uname = (128, 128, 128)   # Grau

        # Model laden
        self.model = self._load_model()
    
    def _load_model(self):
        """
        Lädt das KI-Modell von der Festplatte.
        Versucht zuerst eigenes Modell, fällt bei Fehlern auf YOLOv8n zurück.
        """
        model_path = Path(__file__).parent.parent / 'weights' / 'rt_det_l.pt'

        try: 
            # model = YOLO(model_path)
            model = RTDETR(model_path)
            print(f"Modell geladen von {model_path}")
            print(f"Modell-Klassen: {model.names}")
            
            return model
        except Exception as e:
            print(f"Fehler beim Laden des Modells von {model_path}: {e}")
            # Fallback zum Standard-Modell
            return YOLO('yolov8n.pt')
    
    def get_stats(self):
        """
        Liefert die aktuellen Zählerstände aus dem Thread-Safe Model.
        """
        return self.parking_data.get()
    
    def generate_frames(self, camera_url):
        """
        Generator-Funktion, die unendlich läuft und Bilder (Frames) produziert.
        
        Funktionsweise:
        1. Startet FFmpeg als Unterprozess, der den Stream decodiert.
        2. Liest die rohen Pixeldaten über eine 'Pipe' (Datenleitung) ein.
        3. Wandelt die Bytes in ein NumPy-Array (Bild) um.
        4. Führt periodisch die KI-Erkennung aus (nicht jedes Frame -> Performance).
        5. Zeichnet Boxen und Overlays.
        6. 'Yieldet' das fertige Bild als JPEG-Bytes für den Browser.
        
        Args:
            camera_url (str): URL zum Videostream oder Pfad zur Datei.
        """
        
        # FFmpeg-Befehl: m3u8 -> raw BGR24 frames
        command = [
            'ffmpeg',
            '-re',                      # In nativer Geschwindigkeit    (zum Testen)
            '-stream_loop', '-1',       # Video unendlich wiederholen   (zum Testen)
            '-i', camera_url,
            '-f', 'rawvideo',
            '-pix_fmt', 'bgr24',
            '-an',                      # Kein Audio
            '-vf', 'scale=1920:1080',   # Auflösung erzwingen
            'pipe:1'
        ]

        process = None
        frame_count = 0
        last_inference_time = 0
        frame_skip = 5  # Nur jeden 5. Frame durch YOLO jagen

        # Hier speichern wir die letzten bekannten Boxen zwischen
        last_boxes = []

        try:
            # FFmpeg-Prozess starten
            process = subprocess.Popen(
                command, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE, 
                bufsize=10**8
            )

            print(f"FFmpeg-Stream gestartet: {camera_url}")

            # Frame-Größe berechnen
            frame_size = 1920 * 1080 * 3 # ToDo: ggf. Anpassen

            while True:
                raw_frame = process.stdout.read(frame_size)

                # Stream zu Ende oder Fehler?
                if len(raw_frame) != frame_size:
                    print("Stream unterbrochen oder unvollständiger Frame")

                    # Ausgeben, falls FFmpeg trotzdem nicht funktioniert
                    error_output = process.stderr.read()
                    if error_output:
                        print(f"FFmpeg Fehler Log:\n{error_output.decode('utf-8', errors='ignore')}")
                    break

                # Bytes -> NumPy Array
                frame = np.frombuffer(raw_frame, dtype=np.uint8).reshape((1080, 1920, 3)).copy()

                frame_count += 1
                current_time = time.time()

                # YOLO nur alle X Frames ODER alle 3 Sekunden ausführen
                if frame_count % frame_skip == 0 or (current_time - last_inference_time) > 3:
                    results = self.model(frame, verbose=False)
                    last_inference_time = current_time

                    # Parkplätze zählen
                    current_occupied = 0
                    current_free = 0

                    # Liste leeren für neue Detektionen
                    new_boxes = []

                    for box in results[0].boxes:
                        cls_id = int(box.cls[0])                # ID der Klasse (0, 1, etc.)
                        cls_name = self.model.names[cls_id].lower()  # Name der Klasse (z.B. 'occupied')

                        # Koordinaten holen (x1, y1, x2, y2) als Integer
                        coords = box.xyxy[0].cpu().numpy().astype(int)

                        # Mapping verwenden
                        status = self.class_mapping.get(cls_name, 'unknown')

                        if status == 'occupied':
                            color = self.color_occupied
                            current_occupied += 1
                            label = status
                        elif status == 'free':
                            color = self.color_free
                            current_free += 1
                            label = status
                        else: 
                            color = self.color_uname
                            label = cls_name

                        # Daten für das Zeichnen
                        new_boxes.append({
                            'coords': coords,
                            'color': color,
                            'label': label
                        })
                    
                    # Daten im Model speichern
                    self.parking_data.update(current_occupied, current_free)

                    # Die neuen Boxen werden zu den "letzten bekannten" Boxen
                    last_boxes = new_boxes
                
                # Zeichnen
                # 1. Transparenz erstellen
                overlay = frame.copy()

                for item in last_boxes:
                    x1, y1, x2, y2 = item['coords']
                    box_color = item['color']

                    # Gefülltes Rechteck auf Overlay zeichnen (-1 füllt es)
                    cv2.rectangle(overlay, (x1, y1), (x2, y2), box_color, -1)

                # 2. Overlay mit Original mischen
                alpha = 0.3
                cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

                # 3. Rahmen zeichnen
                for item in last_boxes:
                    x1, y1, x2, y2 = item['coords']
                    box_color = item['color']
                    cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)

                # Frame als JPEG encodieren
                ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                if not ret:
                    print("JPEG-Encoding fehlgeschlagen")
                    continue

                # Als MJPEG-Stream yielden
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            
        except Exception as e:
            print(f"Fehler in generate_frames(): {e}")

        finally:
            # FFmpeg-Prozess beenden
            if process:
                process.terminate()  # Prozess stoppen
                try:
                    process.wait(timeout=5)  # Max 5 Sekunden warten
                except subprocess.TimeoutExpired:
                    process.kill()  # Notfalls hart killen
                
                print("FFmpeg-Prozess beendet")

# Instanz erzeugen, damit wir überall auf das gleiche Objekt zugreifen
detection_service = DetectionService()