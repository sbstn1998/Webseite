from flask import Flask
from config import get_config

# Blueprints aus dem controller Ordner importieren
from controller.main import main

def create_app():
    """
    Erstellt und konfiguriert die Flask-Instanz.
    """

    app = Flask(__name__)
    app.config.from_object(get_config())
    
    # Blueprints registrieren
    app.register_blueprint(main)    
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)