from threading import Lock

class ParkingData:
    """
    Verwaltet den aktuellen Status der Parkplätze (belegt/frei).
    
    WICHTIG: Diese Klasse ist thread-safe implementiert.
    Da der Video-Verarbeitungs-Prozess (Schreiben) und der Web-Server (Lesen)
    gleichzeitig auf diese Daten zugreifen, verhindert der 'Lock', dass
    es zu Konflikten (Race Conditions) kommt oder halbfertige Daten gelesen werden.
    """
    def __init__(self):
        self._data = {
            'total_spaces': 0,
            'occupied_spaces': 0,
            'free_spaces': 0
        }
        self._lock = Lock()
    
    def update(self, occupied, free):
        """
        Aktualisiert die Zählerstände sicher.
        Blockiert andere Zugriffe, bis das Schreiben fertig ist.
        
        Args:
            occupied (int): Anzahl belegter Plätze
            free (int): Anzahl freier Plätze
        """
        with self._lock:
            self._data['occupied_spaces'] = occupied
            self._data['free_spaces'] = free
            self._data['total_spaces'] = occupied + free
    
    def get(self):
        """
        Gibt eine Kopie der aktuellen Daten zurück.
        
        Returns:
            dict: Dictionary mit keys 'total_spaces', 'occupied_spaces', 'free_spaces'
        """
        with self._lock:
            return self._data.copy()