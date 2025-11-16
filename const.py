"""
Constantes pour Smart Thermostat AI.

Copyright (c) 2024 Michaël Abjean-Uguen
Generated with assistance from Claude (Anthropic AI)

Version: 2.1.0
License: MIT
"""

# Domaine de l'intégration
DOMAIN = "smart_thermostat"

# Modes de fonctionnement
MODE_OFF = "off"
MODE_HEAT = "heat"
MODE_AUTO = "auto"

# Nouveaux presets basés sur votre logique
PRESET_COMFORT = "comfort"  # Présence dans la pièce
PRESET_COMFORT_MINUS_1 = "comfort_minus_1"  # Présence maison mais pas dans pièce
PRESET_COMFORT_MINUS_2 = "comfort_minus_2"  # Retour du travail imminent
PRESET_ECO = "eco"  # Absence
PRESET_OFF = "off"  # Arrêt manuel

# Saisons (repris du projet VMC)
SEASON_WINTER = "winter"
SEASON_SPRING = "spring"
SEASON_SUMMER = "summer"
SEASON_AUTUMN = "autumn"

# Attributs personnalisés
ATTR_SEASON = "season"
ATTR_PREDICTION_CONFIDENCE = "prediction_confidence"
ATTR_LEARNING_DATA_POINTS = "learning_data_points"
ATTR_NEXT_MODE_CHANGE = "next_mode_change"
ATTR_SOLAR_GAIN = "solar_gain"
ATTR_WIND_EFFECT = "wind_effect"
ATTR_WINDOW_OPEN = "window_open"
ATTR_DOOR_OPEN = "door_open"
ATTR_PRESENCE_DETECTED = "presence_detected"
ATTR_PERSONS_HOME = "persons_home"
ATTR_WORK_DEPARTURE_DETECTED = "work_departure_detected"
ATTR_CURRENT_MODE_REASON = "current_mode_reason"
ATTR_STORM_DETECTED = "storm_detected"
ATTR_WEATHER_ALERT_ACTIVE = "weather_alert_active"

# Services personnalisés
SERVICE_SET_SEASON = "set_season"
SERVICE_ENABLE_LEARNING = "enable_learning"
SERVICE_DISABLE_LEARNING = "disable_learning"
SERVICE_RESET_LEARNING = "reset_learning"
SERVICE_FORCE_MODE = "force_mode"

# Événements
EVENT_MODE_CHANGED = f"{DOMAIN}_mode_changed"
EVENT_WORK_DEPARTURE = f"{DOMAIN}_work_departure"
EVENT_RETURN_HOME = f"{DOMAIN}_return_home"
EVENT_WINDOW_OPENED = f"{DOMAIN}_window_opened"
EVENT_SEASON_CHANGED = f"{DOMAIN}_season_changed"

# Configuration par défaut - Températures
DEFAULT_TEMP_COMFORT = 20.0
DEFAULT_TEMP_COMFORT_MINUS_1 = 19.0
DEFAULT_TEMP_COMFORT_MINUS_2 = 18.0
DEFAULT_TEMP_ECO = 16.0
DEFAULT_HYSTERESIS = 0.3

# Configuration par défaut - Délais (en minutes)
DEFAULT_WINDOW_OPEN_DELAY = 1  # Délai avant arrêt si fenêtre ouverte (priorité haute)
DEFAULT_DOOR_OPEN_DELAY = 5  # Délai avant arrêt si porte ouverte (priorité normale)
DEFAULT_ABSENCE_DELAY = 60  # Délai avant passage en mode Eco
DEFAULT_WORK_MIN_TIME = 180  # 3h - Temps minimum au travail pour détection
DEFAULT_RETURN_TIMEOUT = 30  # Délai après départ du travail avant passage Eco
DEFAULT_LEARNING_DAYS = 30  # Nombre de jours d'apprentissage

# Détection tempête
STORM_GUST_THRESHOLD = 70  # km/h - Seuil de rafale pour détecter une tempête
STORM_BOOST_HEATING = 1.5  # °C - Augmentation de température si tempête

# Facteurs météo
SOLAR_GAIN_FACTOR = 0.002  # Gain thermique par W/m² (exposition Sud)
WIND_CHILL_FACTOR = 0.05  # Facteur de refroidissement éolien

# Jours de la semaine
WEEKDAYS = [0, 1, 2, 3, 4]  # Lundi à Vendredi
WEEKEND = [5, 6]  # Samedi et Dimanche

# Seuils de confiance pour la prédiction
CONFIDENCE_HIGH = 0.8
CONFIDENCE_MEDIUM = 0.5
CONFIDENCE_LOW = 0.3
