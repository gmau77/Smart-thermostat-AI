"""
Smart Thermostat AI Integration pour Home Assistant.
Thermostat intelligent avec prédiction, apprentissage et gestion des saisons.

Copyright (c) 2024 Michaël Abjean-Uguen
Generated with assistance from Claude (Anthropic AI)

Version: 2.1.0
License: MIT
"""
import logging
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType

_LOGGER = logging.getLogger(__name__)

DOMAIN = "smart_thermostat"
PLATFORMS = [Platform.CLIMATE]

# Intervalle de mise à jour
SCAN_INTERVAL = timedelta(seconds=30)

# Clés de configuration - Entités
CONF_HEATER = "heater_entity"
CONF_TEMP_SENSOR = "temperature_sensor"
CONF_HUMIDITY_SENSOR = "humidity_sensor"
CONF_PRESENCE_SENSOR = "presence_sensor"
CONF_WINDOW_SENSORS = "window_sensors"
CONF_DOOR_SENSORS = "door_sensors"
CONF_PERSONS = "persons"
CONF_WEATHER_TEMP = "weather_temperature"
CONF_WEATHER_HUMIDITY = "weather_humidity"
CONF_SOLAR_RADIATION = "solar_radiation"
CONF_WIND_SPEED = "wind_speed"
CONF_WIND_GUST = "wind_gust"
CONF_WIND_DIRECTION = "wind_direction"
CONF_WEATHER_ALERT = "weather_alert"

# Clés de configuration - Températures
CONF_TEMP_COMFORT = "temp_comfort"
CONF_TEMP_COMFORT_MINUS_1 = "temp_comfort_minus_1"
CONF_TEMP_COMFORT_MINUS_2 = "temp_comfort_minus_2"
CONF_TEMP_ECO = "temp_eco"
CONF_HYSTERESIS = "hysteresis"

# Clés de configuration - Délais
CONF_WINDOW_OPEN_DELAY = "window_open_delay"
CONF_DOOR_OPEN_DELAY = "door_open_delay"
CONF_ABSENCE_DELAY = "absence_delay"
CONF_WORK_MIN_TIME = "work_min_time"
CONF_RETURN_TIMEOUT = "return_timeout"
CONF_LEARNING_DAYS = "learning_days"

# Clés de configuration - Zones de travail
CONF_WORK_ZONES = "work_zones"  # Dict {person_entity: zone_entity}

# Clés de configuration - Saisons
CONF_SEASON = "season"
CONF_AUTO_SEASON = "auto_season"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Configuration via configuration.yaml (optionnel)."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Configuration via l'interface utilisateur (config flow)."""
    _LOGGER.info("Configuration de Smart Thermostat AI pour %s", entry.title)
    
    # Stockage de la configuration
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = entry.data
    
    # Chargement des plateformes
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Déchargement de l'intégration."""
    _LOGGER.info("Déchargement de Smart Thermostat AI pour %s", entry.title)
    
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    
    return unload_ok
