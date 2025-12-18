import os

class BaseConfig:
    """
    Basis-Konfiguration für alle Umgebungen.
    """

    # Von außerhalb setzen (docker oder kubernetes)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    DEBUG = False
    TESTING = False

    # Standard-ULR, falls keine ENV gesetzt ist (fürs lokale Testen)
    CAMERA_URL = os.environ.get('CAMERA_URL') or 'http://10.248.222.113:8080/live/hello.m3u8'

class DevelopmentConfig(BaseConfig):
    """
    Konfiguration für lokale Entwicklung.
    """
    DEBUG = True

class ProductionConfig(BaseConfig):
    """
    Konfiguration für Live-Systeme.
    """
    pass

def get_config():
    """
    Entscheidet anhand der Umgebungsvariable, welche Config geladen wird.
    """
    env = os.environ.get('FLASK_ENV', 'development').lower()

    if env == 'production':
        return ProductionConfig
    
    return DevelopmentConfig