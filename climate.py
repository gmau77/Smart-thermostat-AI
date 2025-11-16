"""
Plateforme Climate pour Smart Thermostat AI.
Thermostat intelligent avec modes prédictifs et apprentissage avancé.

Copyright (c) 2024 Michaël Abjean-Uguen
Generated with assistance from Claude (Anthropic AI)

Version: 2.1.0
License: MIT
"""
import logging
from datetime import datetime, timedelta
from typing import Any, Optional
import statistics

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.components.recorder import get_instance, history
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_TEMPERATURE,
    PRECISION_TENTHS,
    STATE_HOME,
    STATE_NOT_HOME,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import (
    DOMAIN,
    CONF_HEATER,
    CONF_TEMP_SENSOR,
    CONF_HUMIDITY_SENSOR,
    CONF_PRESENCE_SENSOR,
    CONF_WINDOW_SENSORS,
    CONF_DOOR_SENSORS,
    CONF_PERSONS,
    CONF_WEATHER_TEMP,
    CONF_WEATHER_HUMIDITY,
    CONF_SOLAR_RADIATION,
    CONF_WIND_SPEED,
    CONF_WIND_GUST,
    CONF_WIND_DIRECTION,
    CONF_WEATHER_ALERT,
    CONF_TEMP_COMFORT,
    CONF_TEMP_COMFORT_MINUS_1,
    CONF_TEMP_COMFORT_MINUS_2,
    CONF_TEMP_ECO,
    CONF_HYSTERESIS,
    CONF_WINDOW_OPEN_DELAY,
    CONF_DOOR_OPEN_DELAY,
    CONF_ABSENCE_DELAY,
    CONF_WORK_MIN_TIME,
    CONF_RETURN_TIMEOUT,
    CONF_LEARNING_DAYS,
    CONF_WORK_ZONES,
    CONF_SEASON,
    CONF_AUTO_SEASON,
)
from .const import (
    PRESET_COMFORT,
    PRESET_COMFORT_MINUS_1,
    PRESET_COMFORT_MINUS_2,
    PRESET_ECO,
    PRESET_OFF,
    SEASON_WINTER,
    SEASON_SPRING,
    SEASON_SUMMER,
    SEASON_AUTUMN,
    ATTR_SEASON,
    ATTR_PREDICTION_CONFIDENCE,
    ATTR_LEARNING_DATA_POINTS,
    ATTR_WINDOW_OPEN,
    ATTR_DOOR_OPEN,
    ATTR_PRESENCE_DETECTED,
    ATTR_PERSONS_HOME,
    ATTR_WORK_DEPARTURE_DETECTED,
    ATTR_CURRENT_MODE_REASON,
    ATTR_SOLAR_GAIN,
    ATTR_WIND_EFFECT,
    ATTR_STORM_DETECTED,
    ATTR_WEATHER_ALERT_ACTIVE,
    CONFIDENCE_HIGH,
    CONFIDENCE_MEDIUM,
    CONFIDENCE_LOW,
    STORM_GUST_THRESHOLD,
    STORM_BOOST_HEATING,
)

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(seconds=30)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configuration de l'entité climate."""
    config = hass.data[DOMAIN][config_entry.entry_id]
    
    # Extraire les zones de travail depuis la config
    work_zones = {}
    for key, value in config.items():
        if key.startswith("work_zone_") and value and value != "none":
            person = key.replace("work_zone_", "")
            work_zones[person] = value
    
    thermostat = SmartThermostatClimate(
        hass=hass,
        name=config.get("name", "Smart Thermostat"),
        heater_entity=config[CONF_HEATER],
        temp_sensor=config[CONF_TEMP_SENSOR],
        humidity_sensor=config.get(CONF_HUMIDITY_SENSOR),
        presence_sensor=config.get(CONF_PRESENCE_SENSOR),
        window_sensors=config.get(CONF_WINDOW_SENSORS, []),
        door_sensors=config.get(CONF_DOOR_SENSORS, []),
        persons=config.get(CONF_PERSONS, []),
        work_zones=work_zones,
        weather_temp=config.get(CONF_WEATHER_TEMP),
        weather_humidity=config.get(CONF_WEATHER_HUMIDITY),
        solar_radiation=config.get(CONF_SOLAR_RADIATION),
        wind_speed=config.get(CONF_WIND_SPEED),
        wind_gust=config.get(CONF_WIND_GUST),
        wind_direction=config.get(CONF_WIND_DIRECTION),
        weather_alert=config.get(CONF_WEATHER_ALERT),
        temp_comfort=config.get(CONF_TEMP_COMFORT, 20.0),
        temp_comfort_minus_1=config.get(CONF_TEMP_COMFORT_MINUS_1, 19.0),
        temp_comfort_minus_2=config.get(CONF_TEMP_COMFORT_MINUS_2, 18.0),
        temp_eco=config.get(CONF_TEMP_ECO, 16.0),
        hysteresis=config.get(CONF_HYSTERESIS, 0.3),
        window_open_delay=config.get(CONF_WINDOW_OPEN_DELAY, 1),
        door_open_delay=config.get(CONF_DOOR_OPEN_DELAY, 5),
        absence_delay=config.get(CONF_ABSENCE_DELAY, 60),
        work_min_time=config.get(CONF_WORK_MIN_TIME, 180),
        return_timeout=config.get(CONF_RETURN_TIMEOUT, 30),
        learning_days=config.get(CONF_LEARNING_DAYS, 30),
        season=config.get(CONF_SEASON, SEASON_AUTUMN),
        auto_season=config.get(CONF_AUTO_SEASON, True),
        unique_id=config_entry.entry_id,
    )
    
    async_add_entities([thermostat], True)
    _LOGGER.info("Smart Thermostat configuré pour %s", config.get("name"))


class SmartThermostatClimate(ClimateEntity, RestoreEntity):
    """Représente le thermostat intelligent avec modes prédictifs."""

    def __init__(
        self,
        hass: HomeAssistant,
        name: str,
        heater_entity: str,
        temp_sensor: str,
        humidity_sensor: Optional[str],
        presence_sensor: Optional[str],
        window_sensors: list,
        door_sensors: list,
        persons: list,
        work_zones: dict,
        weather_temp: Optional[str],
        weather_humidity: Optional[str],
        solar_radiation: Optional[str],
        wind_speed: Optional[str],
        wind_gust: Optional[str],
        wind_direction: Optional[str],
        weather_alert: Optional[str],
        temp_comfort: float,
        temp_comfort_minus_1: float,
        temp_comfort_minus_2: float,
        temp_eco: float,
        hysteresis: float,
        window_open_delay: int,
        door_open_delay: int,
        absence_delay: int,
        work_min_time: int,
        return_timeout: int,
        learning_days: int,
        season: str,
        auto_season: bool,
        unique_id: str,
    ) -> None:
        """Initialisation du thermostat."""
        self.hass = hass
        self._attr_name = name
        self._attr_unique_id = unique_id
        
        # Entités liées
        self._heater_entity = heater_entity
        self._temp_sensor = temp_sensor
        self._humidity_sensor = humidity_sensor
        self._presence_sensor = presence_sensor
        self._window_sensors = window_sensors if isinstance(window_sensors, list) else []
        self._door_sensors = door_sensors if isinstance(door_sensors, list) else []
        self._persons = persons if isinstance(persons, list) else []
        self._work_zones = work_zones if isinstance(work_zones, dict) else {}
        self._weather_temp = weather_temp
        self._weather_humidity = weather_humidity
        self._solar_radiation = solar_radiation
        self._wind_speed = wind_speed
        self._wind_gust = wind_gust
        self._wind_direction = wind_direction
        self._weather_alert = weather_alert
        
        # Températures cibles
        self._temp_comfort = temp_comfort
        self._temp_comfort_minus_1 = temp_comfort_minus_1
        self._temp_comfort_minus_2 = temp_comfort_minus_2
        self._temp_eco = temp_eco
        self._hysteresis = hysteresis
        
        # Délais (convertir minutes en secondes)
        self._window_open_delay = window_open_delay * 60
        self._door_open_delay = door_open_delay * 60
        self._absence_delay = absence_delay * 60
        self._work_min_time = work_min_time * 60
        self._return_timeout = return_timeout * 60
        self._learning_days = learning_days
        
        # Saison
        self._season = season
        self._auto_season = auto_season
        
        # État du thermostat
        self._hvac_mode = HVACMode.AUTO
        self._preset_mode = PRESET_COMFORT
        self._target_temperature = temp_comfort
        self._current_temperature = None
        self._current_humidity = None
        
        # États avancés
        self._is_heating = False
        self._window_open = False
        self._door_open = False
        self._presence_detected = False
        self._persons_home = []
        self._work_departure_detected = False
        self._current_mode_reason = "Initialisation"
        self._storm_detected = False
        self._weather_alert_active = False
        
        # Timestamps
        self._last_presence_time = None
        self._last_window_open_time = None
        self._last_door_open_time = None
        self._work_departure_time = None
        self._person_work_entry_times = {}  # {person: entry_time}
        
        # Données météo
        self._outdoor_temp = None
        self._outdoor_humidity = None
        self._solar_gain = 0.0
        self._wind_effect = 0.0
        self._wind_avg = 0.0
        self._wind_gust_value = 0.0
        
        # Apprentissage et prédiction
        self._learning_enabled = True
        self._learning_data = []
        self._prediction_confidence = 0.0
        
        # Attributs Climate
        self._attr_temperature_unit = UnitOfTemperature.CELSIUS
        self._attr_precision = PRECISION_TENTHS
        self._attr_supported_features = (
            ClimateEntityFeature.TARGET_TEMPERATURE
            | ClimateEntityFeature.PRESET_MODE
        )
        self._attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT, HVACMode.AUTO]
        self._attr_preset_modes = [
            PRESET_COMFORT,
            PRESET_COMFORT_MINUS_1,
            PRESET_COMFORT_MINUS_2,
            PRESET_ECO,
            PRESET_OFF,
        ]
        self._attr_min_temp = 5.0
        self._attr_max_temp = 30.0
        self._attr_target_temperature_step = 0.5

    async def async_added_to_hass(self) -> None:
        """Appelé quand l'entité est ajoutée à Home Assistant."""
        await super().async_added_to_hass()
        
        # Restaurer l'état précédent
        old_state = await self.async_get_last_state()
        if old_state is not None:
            if old_state.state in [HVACMode.OFF, HVACMode.HEAT, HVACMode.AUTO]:
                self._hvac_mode = HVACMode(old_state.state)
            if old_state.attributes.get("preset_mode"):
                self._preset_mode = old_state.attributes["preset_mode"]
            if old_state.attributes.get(ATTR_TEMPERATURE):
                self._target_temperature = float(old_state.attributes[ATTR_TEMPERATURE])
        
        # Enregistrer les écouteurs d'événements
        entities_to_track = [self._temp_sensor, self._heater_entity]
        
        if self._humidity_sensor:
            entities_to_track.append(self._humidity_sensor)
        if self._presence_sensor:
            entities_to_track.append(self._presence_sensor)
        if self._weather_temp:
            entities_to_track.append(self._weather_temp)
        
        entities_to_track.extend(self._window_sensors)
        entities_to_track.extend(self._door_sensors)
        entities_to_track.extend(self._persons)
        
        async_track_state_change_event(
            self.hass, entities_to_track, self._async_sensor_changed
        )
        
        # Mise à jour périodique
        async_track_time_interval(
            self.hass, self._async_update_thermostat, SCAN_INTERVAL
        )
        
        # Charger l'historique pour l'apprentissage
        await self._async_load_historical_data()
        
        # Mise à jour initiale
        await self._async_update_ha_state()
        
        _LOGGER.info("Thermostat %s initialisé", self.name)

    # ===== PROPRIÉTÉS CLIMATE =====
    
    @property
    def hvac_mode(self) -> HVACMode:
        """Retourne le mode HVAC actuel."""
        return self._hvac_mode

    @property
    def hvac_action(self) -> HVACAction:
        """Retourne l'action HVAC actuelle."""
        if self._hvac_mode == HVACMode.OFF:
            return HVACAction.OFF
        if self._is_heating:
            return HVACAction.HEATING
        return HVACAction.IDLE

    @property
    def current_temperature(self) -> Optional[float]:
        """Retourne la température actuelle."""
        return self._current_temperature

    @property
    def target_temperature(self) -> Optional[float]:
        """Retourne la température cible."""
        return self._target_temperature

    @property
    def preset_mode(self) -> Optional[str]:
        """Retourne le mode preset actuel."""
        return self._preset_mode

    @property
    def current_humidity(self) -> Optional[float]:
        """Retourne l'humidité actuelle."""
        return self._current_humidity

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Retourne les attributs supplémentaires."""
        return {
            ATTR_SEASON: self._season,
            ATTR_WINDOW_OPEN: self._window_open,
            ATTR_DOOR_OPEN: self._door_open,
            ATTR_PRESENCE_DETECTED: self._presence_detected,
            ATTR_PERSONS_HOME: self._persons_home,
            ATTR_WORK_DEPARTURE_DETECTED: self._work_departure_detected,
            ATTR_CURRENT_MODE_REASON: self._current_mode_reason,
            ATTR_PREDICTION_CONFIDENCE: round(self._prediction_confidence, 2),
            ATTR_LEARNING_DATA_POINTS: len(self._learning_data),
            ATTR_SOLAR_GAIN: round(self._solar_gain, 2),
            ATTR_WIND_EFFECT: round(self._wind_effect, 2),
            ATTR_STORM_DETECTED: self._storm_detected,
            ATTR_WEATHER_ALERT_ACTIVE: self._weather_alert_active,
            "outdoor_temperature": self._outdoor_temp,
            "outdoor_humidity": self._outdoor_humidity,
            "wind_average": round(self._wind_avg, 1) if self._wind_avg else None,
            "wind_gust": round(self._wind_gust_value, 1) if self._wind_gust_value else None,
            "learning_enabled": self._learning_enabled,
        }

    # ===== MÉTHODES DE CONTRÔLE =====

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Définir le mode HVAC."""
        if hvac_mode not in self._attr_hvac_modes:
            _LOGGER.error("Mode HVAC non supporté: %s", hvac_mode)
            return
        
        self._hvac_mode = hvac_mode
        self._current_mode_reason = f"Mode manuel: {hvac_mode}"
        
        if hvac_mode == HVACMode.OFF:
            await self._async_turn_off_heater()
            self._is_heating = False
        else:
            await self._async_control_heating()
        
        self.async_write_ha_state()
        _LOGGER.info("Mode HVAC changé en %s pour %s", hvac_mode, self.name)

    async def async_set_temperature(self, **kwargs) -> None:
        """Définir la température cible."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return
        
        self._target_temperature = temperature
        self._current_mode_reason = f"Température manuelle: {temperature}°C"
        await self._async_control_heating()
        self.async_write_ha_state()
        _LOGGER.info("Température cible définie à %.1f°C pour %s", temperature, self.name)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Définir le mode preset."""
        if preset_mode not in self._attr_preset_modes:
            _LOGGER.error("Mode preset non supporté: %s", preset_mode)
            return
        
        self._preset_mode = preset_mode
        self._current_mode_reason = f"Mode manuel: {preset_mode}"
        
        # Définir la température selon le preset
        if preset_mode == PRESET_COMFORT:
            self._target_temperature = self._temp_comfort
        elif preset_mode == PRESET_COMFORT_MINUS_1:
            self._target_temperature = self._temp_comfort_minus_1
        elif preset_mode == PRESET_COMFORT_MINUS_2:
            self._target_temperature = self._temp_comfort_minus_2
        elif preset_mode == PRESET_ECO:
            self._target_temperature = self._temp_eco
        elif preset_mode == PRESET_OFF:
            await self.async_set_hvac_mode(HVACMode.OFF)
            return
        
        await self._async_control_heating()
        self.async_write_ha_state()
        _LOGGER.info("Mode preset changé en %s pour %s", preset_mode, self.name)

    # ===== GESTION DES SAISONS =====

    def _get_current_season(self) -> str:
        """Détermine la saison automatiquement selon le mois."""
        if not self._auto_season:
            return self._season
        
        month = datetime.now().month
        
        if month in [12, 1, 2]:
            return SEASON_WINTER
        elif month in [3, 4, 5]:
            return SEASON_SPRING
        elif month in [6, 7, 8]:
            return SEASON_SUMMER
        else:  # 9, 10, 11
            return SEASON_AUTUMN

    def _is_heating_season(self) -> bool:
        """Vérifie si on est en saison de chauffage."""
        season = self._get_current_season()
        return season in [SEASON_AUTUMN, SEASON_WINTER, SEASON_SPRING]

    # ===== DÉTECTION PRÉSENCE ET ABSENCE =====

    def _check_openings(self) -> tuple[bool, bool]:
        """
        Vérifie les ouvertures (fenêtres et portes).
        Retourne (window_open, door_open)
        """
        window_open = False
        door_open = False
        
        # Vérifier les fenêtres (priorité haute)
        for sensor in self._window_sensors:
            state = self.hass.states.get(sensor)
            if state and state.state == STATE_ON:
                window_open = True
                break
        
        # Vérifier les portes (priorité normale)
        for sensor in self._door_sensors:
            state = self.hass.states.get(sensor)
            if state and state.state == STATE_ON:
                door_open = True
                break
        
        return window_open, door_open

    def _check_presence_in_room(self) -> bool:
        """Vérifie la présence dans la pièce."""
        if self._presence_sensor:
            state = self.hass.states.get(self._presence_sensor)
            if state and state.state == STATE_ON:
                self._last_presence_time = datetime.now()
                return True
        return False

    def _check_persons_home(self) -> list[str]:
        """Vérifie quelles personnes sont à la maison."""
        persons_home = []
        
        for person in self._persons:
            state = self.hass.states.get(person)
            if state and state.state == STATE_HOME:
                persons_home.append(person)
        
        return persons_home

    def _is_person_at_work(self, person: str) -> bool:
        """Vérifie si une personne est dans sa zone de travail."""
        if person not in self._work_zones:
            return False
        
        work_zone = self._work_zones[person]
        person_state = self.hass.states.get(person)
        
        if not person_state:
            return False
        
        # Vérifier si la personne est dans la zone de travail
        return person_state.state == work_zone.replace("zone.", "")

    def _check_work_departure(self) -> Optional[str]:
        """
        Vérifie si quelqu'un quitte son travail après y avoir passé suffisamment de temps.
        Retourne le nom de la personne concernée ou None.
        """
        now = datetime.now()
        
        for person in self._persons:
            # La personne était-elle au travail ?
            if person in self._person_work_entry_times:
                # Est-elle encore au travail ?
                if self._is_person_at_work(person):
                    continue
                
                # Elle n'est plus au travail
                entry_time = self._person_work_entry_times[person]
                work_duration = (now - entry_time).total_seconds()
                
                # A-t-elle passé assez de temps au travail ?
                if work_duration >= self._work_min_time:
                    # Supprimer l'entrée et signaler le départ
                    del self._person_work_entry_times[person]
                    _LOGGER.info("%s quitte le travail après %.1f heures", 
                               person, work_duration / 3600)
                    return person
                else:
                    # Pas assez de temps, réinitialiser
                    del self._person_work_entry_times[person]
            
            # Vérifier si la personne entre au travail maintenant
            elif self._is_person_at_work(person):
                self._person_work_entry_times[person] = now
                _LOGGER.debug("%s entre au travail", person)
        
        return None

    def _check_storm_and_alert(self) -> tuple[bool, bool]:
        """
        Vérifie les conditions de tempête et les alertes météo.
        Retourne (storm_detected, weather_alert_active)
        """
        storm_detected = False
        weather_alert_active = False
        
        # Vérifier les rafales de vent pour détecter une tempête
        if self._wind_gust:
            state = self.hass.states.get(self._wind_gust)
            if state and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                try:
                    gust_speed = float(state.state)
                    self._wind_gust_value = gust_speed
                    
                    if gust_speed >= STORM_GUST_THRESHOLD:
                        storm_detected = True
                        _LOGGER.warning("Tempête détectée : rafales à %.1f km/h", gust_speed)
                except (ValueError, TypeError):
                    pass
        
        # Vérifier l'alerte Météo-France
        if self._weather_alert:
            state = self.hass.states.get(self._weather_alert)
            if state and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN, "Vert", "vert", "None", "none"):
                weather_alert_active = True
                _LOGGER.info("Alerte météo active : %s", state.state)
        
        return storm_detected, weather_alert_active

    # ===== LOGIQUE DES MODES INTELLIGENTS =====

    def _determine_smart_mode(self) -> tuple[str, float, str]:
        """
        Détermine le mode et la température selon la logique intelligente.
        Retourne (preset_mode, target_temp, reason)
        """
        # Vérifier la saison
        season = self._get_current_season()
        self._season = season
        
        # Si pas en saison de chauffage et personne n'est là : mode Eco
        if not self._is_heating_season():
            return PRESET_ECO, self._temp_eco, "Saison été : pas de chauffage"
        
        # Vérifier la présence dans la pièce
        presence_in_room = self._check_presence_in_room()
        
        # Vérifier la présence à la maison
        persons_home = self._check_persons_home()
        self._persons_home = persons_home
        someone_home = len(persons_home) > 0
        
        # Vérifier le départ du travail
        person_leaving_work = self._check_work_departure()
        
        if person_leaving_work:
            self._work_departure_detected = True
            self._work_departure_time = datetime.now()
        
        # Logique des modes selon vos spécifications :
        
        # 1. Confort : personne à la maison + présence dans chambre
        if someone_home and presence_in_room:
            return PRESET_COMFORT, self._temp_comfort, "Présence détectée dans la pièce"
        
        # 2. Confort -1°C : personne à la maison mais pas de présence dans chambre
        if someone_home and not presence_in_room:
            # Vérifier si la prédiction suggère un mode plus élevé
            confidence = self._get_prediction_confidence()
            
            if confidence < CONFIDENCE_MEDIUM:
                # Conditions défavorables : passer en Confort
                return PRESET_COMFORT, self._temp_comfort, "Conditions défavorables (faible confiance)"
            
            return PRESET_COMFORT_MINUS_1, self._temp_comfort_minus_1, "Personne à la maison, pas dans la pièce"
        
        # 3. Confort -2°C : quelqu'un quitte le travail
        if self._work_departure_detected and self._work_departure_time:
            elapsed = (datetime.now() - self._work_departure_time).total_seconds()
            
            # Dans le délai après départ du travail
            if elapsed < self._return_timeout:
                # Vérifier la confiance de prédiction
                confidence = self._get_prediction_confidence()
                
                if confidence < CONFIDENCE_LOW:
                    # Très faible confiance : passer en Confort
                    return PRESET_COMFORT, self._temp_comfort, "Retour imminent, conditions très défavorables"
                elif confidence < CONFIDENCE_MEDIUM:
                    # Faible confiance : passer en Confort -1
                    return PRESET_COMFORT_MINUS_1, self._temp_comfort_minus_1, "Retour imminent, conditions défavorables"
                
                return PRESET_COMFORT_MINUS_2, self._temp_comfort_minus_2, "Retour du travail imminent"
            else:
                # Timeout dépassé : réinitialiser
                self._work_departure_detected = False
                self._work_departure_time = None
        
        # 4. Eco / Absence : personne n'est à la maison depuis X minutes
        if not someone_home:
            if self._last_presence_time:
                absence_duration = (datetime.now() - self._last_presence_time).total_seconds()
                if absence_duration >= self._absence_delay:
                    return PRESET_ECO, self._temp_eco, f"Absence prolongée ({absence_duration/60:.0f} min)"
            
            # Absence récente : garder un mode de transition
            return PRESET_COMFORT_MINUS_2, self._temp_comfort_minus_2, "Absence récente"
        
        # Par défaut : Eco
        return PRESET_ECO, self._temp_eco, "Mode par défaut"

    # ===== APPRENTISSAGE AVANCÉ AVEC HISTORIQUE =====

    async def _async_load_historical_data(self) -> None:
        """
        Charge l'historique des données depuis Home Assistant.
        Analyse les corrélations température intérieure/extérieure/météo.
        """
        try:
            start_time = dt_util.utcnow() - timedelta(days=self._learning_days)
            
            # Entités à historiser
            entities_to_fetch = [self._temp_sensor]
            if self._weather_temp:
                entities_to_fetch.append(self._weather_temp)
            if self._solar_radiation:
                entities_to_fetch.append(self._solar_radiation)
            if self._wind_speed:
                entities_to_fetch.append(self._wind_speed)
            if self._humidity_sensor:
                entities_to_fetch.append(self._humidity_sensor)
            if self._weather_humidity:
                entities_to_fetch.append(self._weather_humidity)
            
            # Récupérer l'historique
            history_list = await get_instance(self.hass).async_add_executor_job(
                history.get_significant_states,
                self.hass,
                start_time,
                None,
                entities_to_fetch,
                None,
                True,
            )
            
            if not history_list:
                _LOGGER.warning("Aucun historique disponible pour l'apprentissage")
                return
            
            # Parser les données
            for entity_id, states in history_list.items():
                for state in states:
                    if state.state in (STATE_UNKNOWN, STATE_UNAVAILABLE):
                        continue
                    
                    try:
                        timestamp = state.last_changed
                        value = float(state.state)
                        
                        # Stocker dans learning_data
                        data_point = {
                            "timestamp": timestamp,
                            "entity": entity_id,
                            "value": value,
                        }
                        self._learning_data.append(data_point)
                    
                    except (ValueError, TypeError):
                        continue
            
            _LOGGER.info("Chargé %d points de données historiques pour l'apprentissage", 
                        len(self._learning_data))
        
        except Exception as e:
            _LOGGER.error("Erreur lors du chargement de l'historique: %s", e)

    def _get_prediction_confidence(self) -> float:
        """
        Calcule un score de confiance pour la prédiction basé sur :
        - Les données météo actuelles vs historique
        - La stabilité des conditions
        - La quantité de données d'apprentissage
        """
        if len(self._learning_data) < 100:
            # Pas assez de données
            return CONFIDENCE_LOW
        
        confidence = 1.0
        
        # Facteur 1 : Quantité de données
        data_factor = min(len(self._learning_data) / 1000, 1.0)
        confidence *= (0.5 + 0.5 * data_factor)
        
        # Facteur 2 : Conditions météo favorables
        if self._outdoor_temp is not None:
            # Calculer la variation de température extérieure récente
            recent_outdoor_temps = [
                d["value"] for d in self._learning_data[-100:]
                if d["entity"] == self._weather_temp
            ]
            
            if len(recent_outdoor_temps) > 10:
                temp_variation = statistics.stdev(recent_outdoor_temps)
                
                # Faible variation = haute confiance
                if temp_variation < 2.0:
                    confidence *= 1.0
                elif temp_variation < 5.0:
                    confidence *= 0.8
                else:
                    confidence *= 0.6
        
        # Facteur 3 : Gain solaire (impact positif)
        if self._solar_gain > 1.0:
            confidence *= 1.1  # Boost de confiance si fort ensoleillement
        
        # Facteur 4 : Vent fort (impact négatif)
        if self._wind_effect > 1.0:
            confidence *= 0.9
        
        return min(max(confidence, 0.0), 1.0)

    def _calculate_weather_adjustments(self) -> None:
        """
        Calcule les ajustements météorologiques optimisés.
        Prend en compte : radiation solaire, vent moyen, rafales, tempête, alerte météo.
        """
        # Gain solaire pour exposition Sud
        if self._solar_radiation:
            state = self.hass.states.get(self._solar_radiation)
            if state and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                try:
                    radiation = float(state.state)
                    # Exposition Sud : gain maximal
                    # Plus de radiation = moins de chauffage nécessaire
                    self._solar_gain = min(radiation * 0.002, 3.0)
                except (ValueError, TypeError):
                    self._solar_gain = 0.0
        
        # Effet du vent moyen
        wind_effect = 0.0
        if self._wind_speed:
            state = self.hass.states.get(self._wind_speed)
            if state and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                try:
                    wind_avg = float(state.state)
                    self._wind_avg = wind_avg
                    # Vent moyen = déperdition normale
                    wind_effect = min(wind_avg * 0.05, 2.0)
                except (ValueError, TypeError):
                    pass
        
        # Vérifier tempête et alerte météo
        storm, alert = self._check_storm_and_alert()
        self._storm_detected = storm
        self._weather_alert_active = alert
        
        # Augmenter l'effet du vent si tempête ou alerte
        if storm:
            wind_effect += STORM_BOOST_HEATING
            _LOGGER.warning("Tempête : augmentation du chauffage de %.1f°C", STORM_BOOST_HEATING)
        
        if alert:
            wind_effect += 0.5  # Boost supplémentaire si alerte météo
            _LOGGER.info("Alerte météo : augmentation du chauffage de 0.5°C")
        
        self._wind_effect = min(wind_effect, 3.0)  # Limiter à 3°C max

    def _adjust_temperature_for_weather(self, base_temp: float) -> float:
        """
        Ajuste la température cible selon les conditions météo et la confiance.
        """
        # Calculer les ajustements météo
        self._calculate_weather_adjustments()
        
        adjusted = base_temp
        
        # Appliquer le gain solaire (réduire la consigne)
        adjusted -= self._solar_gain
        
        # Appliquer l'effet du vent (augmenter la consigne)
        adjusted += self._wind_effect
        
        # Limiter les ajustements
        return max(min(adjusted, base_temp + 2.0), base_temp - 2.0)

    # ===== CONTRÔLE DU CHAUFFAGE =====

    async def _async_control_heating(self) -> None:
        """Logique principale de contrôle du chauffage."""
        # Si mode OFF, éteindre
        if self._hvac_mode == HVACMode.OFF:
            if self._is_heating:
                await self._async_turn_off_heater()
            return
        
        # Vérifier les ouvertures (fenêtres et portes)
        window_open, door_open = self._check_openings()
        
        # Gestion FENÊTRE (priorité HAUTE - air extérieur direct)
        if window_open and not self._window_open:
            self._window_open = True
            self._last_window_open_time = datetime.now()
            _LOGGER.warning("⚠️  FENÊTRE ouverte (priorité haute) dans %s", self.name)
            return
        
        if window_open:
            # Fenêtre ouverte : réaction rapide (délai court)
            if self._last_window_open_time:
                elapsed = (datetime.now() - self._last_window_open_time).total_seconds()
                if elapsed > self._window_open_delay:
                    if self._is_heating:
                        await self._async_turn_off_heater()
                        _LOGGER.info("❄️  Chauffage coupé : fenêtre ouverte depuis %.0f secondes", elapsed)
            return
        else:
            self._window_open = False
            self._last_window_open_time = None
        
        # Gestion PORTE (priorité NORMALE - circulation intérieure)
        if door_open and not self._door_open:
            self._door_open = True
            self._last_door_open_time = datetime.now()
            _LOGGER.info("🚪 Porte ouverte (priorité normale) dans %s", self.name)
        
        if door_open:
            # Porte ouverte : réaction plus lente (délai plus long)
            if self._last_door_open_time:
                elapsed = (datetime.now() - self._last_door_open_time).total_seconds()
                if elapsed > self._door_open_delay:
                    if self._is_heating:
                        await self._async_turn_off_heater()
                        _LOGGER.info("❄️  Chauffage coupé : porte ouverte depuis %.0f secondes", elapsed)
            return
        else:
            self._door_open = False
            self._last_door_open_time = None
        
        # Vérifier la température actuelle
        if self._current_temperature is None:
            _LOGGER.warning("Température actuelle non disponible pour %s", self.name)
            return
        
        # Déterminer la température cible
        if self._hvac_mode == HVACMode.AUTO:
            # Mode automatique : utiliser la logique intelligente
            preset, target, reason = self._determine_smart_mode()
            
            self._preset_mode = preset
            self._target_temperature = target
            self._current_mode_reason = reason
            
            # Ajuster selon la météo
            target = self._adjust_temperature_for_weather(target)
            
            # Calculer la confiance
            self._prediction_confidence = self._get_prediction_confidence()
            
            _LOGGER.debug("Mode auto: %s (%.1f°C) - %s - Confiance: %.2f", 
                         preset, target, reason, self._prediction_confidence)
        else:
            # Mode manuel
            target = self._target_temperature
        
        # Logique d'hystérésis
        if self._is_heating:
            if self._current_temperature >= (target + self._hysteresis):
                await self._async_turn_off_heater()
        else:
            if self._current_temperature < (target - self._hysteresis):
                await self._async_turn_on_heater()

    async def _async_turn_on_heater(self) -> None:
        """Allume le radiateur."""
        _LOGGER.info("Allumage du chauffage dans %s", self.name)
        
        await self.hass.services.async_call(
            "climate",
            "set_hvac_mode",
            {"entity_id": self._heater_entity, "hvac_mode": "heat"},
            blocking=True,
        )
        
        await self.hass.services.async_call(
            "climate",
            "set_temperature",
            {
                "entity_id": self._heater_entity,
                "temperature": self._target_temperature,
            },
            blocking=True,
        )
        
        self._is_heating = True
        self.async_write_ha_state()

    async def _async_turn_off_heater(self) -> None:
        """Éteint le radiateur."""
        _LOGGER.info("Extinction du chauffage dans %s", self.name)
        
        await self.hass.services.async_call(
            "climate",
            "set_hvac_mode",
            {"entity_id": self._heater_entity, "hvac_mode": "off"},
            blocking=True,
        )
        
        self._is_heating = False
        self.async_write_ha_state()

    # ===== MISE À JOUR ET CALLBACKS =====

    @callback
    def _async_sensor_changed(self, event) -> None:
        """Appelé quand un capteur change d'état."""
        new_state = event.data.get("new_state")
        entity_id = event.data.get("entity_id")
        
        if new_state is None or new_state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return
        
        # Température intérieure
        if entity_id == self._temp_sensor:
            try:
                self._current_temperature = float(new_state.state)
                
                # Enregistrer pour l'apprentissage
                self._learning_data.append({
                    "timestamp": datetime.now(),
                    "entity": entity_id,
                    "value": self._current_temperature,
                })
                
                # Limiter la taille des données
                if len(self._learning_data) > 10000:
                    self._learning_data = self._learning_data[-5000:]
                
                self.hass.async_create_task(self._async_control_heating())
            except (ValueError, TypeError):
                _LOGGER.error("Température invalide: %s", new_state.state)
        
        # Humidité intérieure
        elif entity_id == self._humidity_sensor:
            try:
                self._current_humidity = float(new_state.state)
            except (ValueError, TypeError):
                pass
        
        # Capteurs d'ouverture
        elif entity_id in self._window_sensors or entity_id in self._door_sensors:
            self.hass.async_create_task(self._async_control_heating())
        
        # Capteur de présence
        elif entity_id == self._presence_sensor:
            self._presence_detected = new_state.state == STATE_ON
            if self._presence_detected:
                self._last_presence_time = datetime.now()
            self.hass.async_create_task(self._async_control_heating())
        
        # Personnes
        elif entity_id in self._persons:
            self.hass.async_create_task(self._async_control_heating())
        
        # Température extérieure
        elif entity_id == self._weather_temp:
            try:
                temp = float(new_state.state)
                self._outdoor_temp = temp
                
                # Enregistrer pour l'apprentissage
                self._learning_data.append({
                    "timestamp": datetime.now(),
                    "entity": entity_id,
                    "value": temp,
                })
            except (ValueError, TypeError):
                pass
        
        # Humidité extérieure
        elif entity_id == self._weather_humidity:
            try:
                humidity = float(new_state.state)
                self._outdoor_humidity = humidity
                
                # Enregistrer pour l'apprentissage
                self._learning_data.append({
                    "timestamp": datetime.now(),
                    "entity": entity_id,
                    "value": humidity,
                })
            except (ValueError, TypeError):
                pass
        
        # Radiation solaire
        elif entity_id == self._solar_radiation:
            try:
                radiation = float(new_state.state)
                
                # Enregistrer pour l'apprentissage
                self._learning_data.append({
                    "timestamp": datetime.now(),
                    "entity": entity_id,
                    "value": radiation,
                })
            except (ValueError, TypeError):
                pass
        
        # Vitesse du vent
        elif entity_id == self._wind_speed:
            try:
                wind = float(new_state.state)
                
                # Enregistrer pour l'apprentissage
                self._learning_data.append({
                    "timestamp": datetime.now(),
                    "entity": entity_id,
                    "value": wind,
                })
            except (ValueError, TypeError):
                pass
        
        self.async_write_ha_state()

    async def _async_update_thermostat(self, now=None) -> None:
        """Mise à jour périodique du thermostat."""
        # Contrôle du chauffage
        await self._async_control_heating()
        
        self.async_write_ha_state()

    async def _async_update_ha_state(self) -> None:
        """Mise à jour initiale de l'état."""
        # Lire la température actuelle
        temp_state = self.hass.states.get(self._temp_sensor)
        if temp_state and temp_state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            try:
                self._current_temperature = float(temp_state.state)
            except (ValueError, TypeError):
                pass
        
        # Lire l'humidité
        if self._humidity_sensor:
            humidity_state = self.hass.states.get(self._humidity_sensor)
            if humidity_state and humidity_state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                try:
                    self._current_humidity = float(humidity_state.state)
                except (ValueError, TypeError):
                    pass
        
        # Lire la température extérieure
        if self._weather_temp:
            weather_state = self.hass.states.get(self._weather_temp)
            if weather_state and weather_state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                try:
                    self._outdoor_temp = float(weather_state.state)
                except (ValueError, TypeError):
                    pass
        
        # Contrôle initial
        await self._async_control_heating()
