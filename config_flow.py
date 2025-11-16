"""
Config flow pour Smart Thermostat AI avec paramètres avancés.

Copyright (c) 2024 Michaël Abjean-Uguen
Generated with assistance from Claude (Anthropic AI)

Version: 2.1.0
License: MIT
"""
import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import selector
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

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
    DEFAULT_TEMP_COMFORT,
    DEFAULT_TEMP_COMFORT_MINUS_1,
    DEFAULT_TEMP_COMFORT_MINUS_2,
    DEFAULT_TEMP_ECO,
    DEFAULT_HYSTERESIS,
    DEFAULT_WINDOW_OPEN_DELAY,
    DEFAULT_DOOR_OPEN_DELAY,
    DEFAULT_ABSENCE_DELAY,
    DEFAULT_WORK_MIN_TIME,
    DEFAULT_RETURN_TIMEOUT,
    DEFAULT_LEARNING_DAYS,
    SEASON_WINTER,
    SEASON_SPRING,
    SEASON_SUMMER,
    SEASON_AUTUMN,
)

_LOGGER = logging.getLogger(__name__)


def get_all_zones(hass: HomeAssistant) -> list[str]:
    """Récupère toutes les zones configurées dans Home Assistant."""
    zones = []
    for entity_id in hass.states.async_entity_ids("zone"):
        state = hass.states.get(entity_id)
        if state:
            zones.append(entity_id)
    return zones


def get_all_persons(hass: HomeAssistant) -> list[str]:
    """Récupère toutes les personnes configurées dans Home Assistant."""
    persons = []
    for entity_id in hass.states.async_entity_ids("person"):
        state = hass.states.get(entity_id)
        if state:
            persons.append(entity_id)
    return persons


class SmartThermostatConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Gestion de la configuration du thermostat."""

    VERSION = 2

    def __init__(self):
        """Initialisation."""
        self.data = {}
        self.zones = []
        self.persons = []

    async def async_step_user(self, user_input=None):
        """Étape 1: Configuration de base."""
        errors = {}

        if user_input is not None:
            # Validation
            heater = user_input.get(CONF_HEATER)
            temp_sensor = user_input.get(CONF_TEMP_SENSOR)
            
            if not heater or not temp_sensor:
                errors["base"] = "missing_required"
            else:
                state_heater = self.hass.states.get(heater)
                state_temp = self.hass.states.get(temp_sensor)
                
                if not state_heater:
                    errors[CONF_HEATER] = "entity_not_found"
                if not state_temp:
                    errors[CONF_TEMP_SENSOR] = "entity_not_found"
                
                if not errors:
                    self.data = user_input
                    return await self.async_step_sensors()

        data_schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default="Chambre Parentale"): str,
                vol.Required(CONF_HEATER): EntitySelector(
                    EntitySelectorConfig(domain="climate")
                ),
                vol.Required(CONF_TEMP_SENSOR): EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="temperature")
                ),
                vol.Optional(CONF_HUMIDITY_SENSOR): EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="humidity")
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )

    async def async_step_sensors(self, user_input=None):
        """Étape 2: Configuration des capteurs."""
        errors = {}

        if user_input is not None:
            self.data.update(user_input)
            
            # Récupérer les zones et personnes pour l'étape suivante
            self.zones = get_all_zones(self.hass)
            self.persons = get_all_persons(self.hass)
            
            return await self.async_step_persons_zones()

        data_schema = vol.Schema(
            {
                vol.Optional(CONF_PRESENCE_SENSOR): EntitySelector(
                    EntitySelectorConfig(domain="binary_sensor", device_class="occupancy")
                ),
                vol.Optional(CONF_WINDOW_SENSORS): EntitySelector(
                    EntitySelectorConfig(
                        domain="binary_sensor",
                        multiple=True,
                    )
                ),
                vol.Optional(CONF_DOOR_SENSORS): EntitySelector(
                    EntitySelectorConfig(
                        domain="binary_sensor",
                        multiple=True,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="sensors",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "window_desc": "Sélectionnez les capteurs de FENÊTRES (priorité haute)",
                "door_desc": "Sélectionnez les capteurs de PORTES (priorité normale)",
            },
        )

    async def async_step_persons_zones(self, user_input=None):
        """Étape 3: Configuration des personnes et zones de travail."""
        errors = {}

        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_weather()

        # Créer le schéma dynamiquement selon les personnes disponibles
        data_schema_dict = {
            vol.Optional(CONF_PERSONS): EntitySelector(
                EntitySelectorConfig(domain="person", multiple=True)
            ),
        }

        # Ajouter un sélecteur de zone pour chaque personne trouvée
        if self.persons:
            zone_options = [{"label": "Aucune", "value": "none"}]
            zone_options.extend([
                {"label": z.replace("zone.", "").replace("_", " ").title(), "value": z} 
                for z in self.zones
            ])
            
            for person in self.persons:
                person_name = person.replace("person.", "").replace("_", " ").title()
                data_schema_dict[vol.Optional(f"work_zone_{person}")] = SelectSelector(
                    SelectSelectorConfig(
                        options=zone_options,
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                )

        data_schema = vol.Schema(data_schema_dict)

        # Créer une description claire pour chaque personne
        persons_list = "\n".join([
            f"• {p.replace('person.', '').replace('_', ' ').title()}" 
            for p in self.persons
        ])

        return self.async_show_form(
            step_id="persons_zones",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "persons_found": str(len(self.persons)),
                "zones_found": str(len(self.zones)),
                "persons_list": persons_list if persons_list else "Aucune personne trouvée",
                "instruction": "Pour chaque personne, sélectionnez sa zone de travail (optionnel)",
            },
        )

    async def async_step_weather(self, user_input=None):
        """Étape 4: Configuration météo."""
        errors = {}

        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_temperatures()

        data_schema = vol.Schema(
            {
                vol.Optional(CONF_WEATHER_TEMP): EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="temperature")
                ),
                vol.Optional(CONF_WEATHER_HUMIDITY): EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="humidity")
                ),
                vol.Optional(CONF_SOLAR_RADIATION): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_WIND_SPEED): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_WIND_GUST): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_WIND_DIRECTION): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
                vol.Optional(CONF_WEATHER_ALERT): EntitySelector(
                    EntitySelectorConfig(domain="sensor")
                ),
            }
        )

        return self.async_show_form(
            step_id="weather",
            data_schema=data_schema,
            errors=errors,
            description_placeholders={
                "wind_speed_desc": "Vitesse moyenne du vent",
                "wind_gust_desc": "Rafales de vent (détection tempête)",
                "wind_direction_desc": "Direction du vent (cardinal ou degrés)",
                "weather_alert_desc": "Alerte météo (ex: Météo-France)",
            },
        )

    async def async_step_temperatures(self, user_input=None):
        """Étape 5: Configuration des températures."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_delays()

        data_schema = vol.Schema(
            {
                vol.Required(
                    CONF_TEMP_COMFORT, default=DEFAULT_TEMP_COMFORT
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=15, max=25, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Required(
                    CONF_TEMP_COMFORT_MINUS_1, default=DEFAULT_TEMP_COMFORT_MINUS_1
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=14, max=24, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Required(
                    CONF_TEMP_COMFORT_MINUS_2, default=DEFAULT_TEMP_COMFORT_MINUS_2
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=13, max=23, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Required(
                    CONF_TEMP_ECO, default=DEFAULT_TEMP_ECO
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=10, max=20, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Required(
                    CONF_HYSTERESIS, default=DEFAULT_HYSTERESIS
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.1, max=2.0, step=0.1, mode=NumberSelectorMode.SLIDER
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="temperatures",
            data_schema=data_schema,
        )

    async def async_step_delays(self, user_input=None):
        """Étape 6: Configuration des délais."""
        if user_input is not None:
            self.data.update(user_input)
            return await self.async_step_season()

        data_schema = vol.Schema(
            {
                vol.Required(
                    CONF_WINDOW_OPEN_DELAY, default=DEFAULT_WINDOW_OPEN_DELAY
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0, max=10, step=1, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="min"
                    )
                ),
                vol.Required(
                    CONF_DOOR_OPEN_DELAY, default=DEFAULT_DOOR_OPEN_DELAY
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0, max=30, step=1, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="min"
                    )
                ),
                vol.Required(
                    CONF_ABSENCE_DELAY, default=DEFAULT_ABSENCE_DELAY
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=15, max=240, step=15, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="min"
                    )
                ),
                vol.Required(
                    CONF_WORK_MIN_TIME, default=DEFAULT_WORK_MIN_TIME
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=60, max=480, step=30, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="min"
                    )
                ),
                vol.Required(
                    CONF_RETURN_TIMEOUT, default=DEFAULT_RETURN_TIMEOUT
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=10, max=120, step=10, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="min"
                    )
                ),
                vol.Required(
                    CONF_LEARNING_DAYS, default=DEFAULT_LEARNING_DAYS
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=7, max=90, step=7, mode=NumberSelectorMode.SLIDER,
                        unit_of_measurement="jours"
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="delays",
            data_schema=data_schema,
            description_placeholders={
                "window_delay_desc": "Fenêtre ouverte : air extérieur direct (priorité haute)",
                "door_delay_desc": "Porte ouverte : circulation intérieure (priorité normale)",
                "absence_delay_desc": "Durée d'absence avant passage en mode Éco",
                "work_time_desc": "Temps minimum au travail pour détecter un retour",
                "return_desc": "Délai après départ du travail avant mode Éco si pas de retour",
                "learning_desc": "Nombre de jours de données historiques pour l'apprentissage IA",
            },
        )

    async def async_step_season(self, user_input=None):
        """Étape 7: Configuration de la saison."""
        if user_input is not None:
            self.data.update(user_input)
            
            # Créer l'entrée de configuration
            return self.async_create_entry(
                title=self.data[CONF_NAME],
                data=self.data,
            )

        data_schema = vol.Schema(
            {
                vol.Required(CONF_AUTO_SEASON, default=True): selector.BooleanSelector(),
                vol.Optional(CONF_SEASON, default=SEASON_AUTUMN): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            {"label": "Hiver", "value": SEASON_WINTER},
                            {"label": "Printemps", "value": SEASON_SPRING},
                            {"label": "Été", "value": SEASON_SUMMER},
                            {"label": "Automne", "value": SEASON_AUTUMN},
                        ],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="season",
            data_schema=data_schema,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Obtenir le flux d'options."""
        return SmartThermostatOptionsFlow(config_entry)


class SmartThermostatOptionsFlow(config_entries.OptionsFlow):
    """Gestion des options du thermostat."""

    def __init__(self, config_entry):
        """Initialisation."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Gestion des options."""
        if user_input is not None:
            # Mettre à jour la configuration
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={**self.config_entry.data, **user_input}
            )
            return self.async_create_entry(title="", data={})

        # Récupérer les valeurs actuelles
        data = self.config_entry.data

        options_schema = vol.Schema(
            {
                vol.Optional(
                    CONF_TEMP_COMFORT,
                    default=data.get(CONF_TEMP_COMFORT, DEFAULT_TEMP_COMFORT),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=15, max=25, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Optional(
                    CONF_TEMP_COMFORT_MINUS_1,
                    default=data.get(CONF_TEMP_COMFORT_MINUS_1, DEFAULT_TEMP_COMFORT_MINUS_1),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=14, max=24, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Optional(
                    CONF_TEMP_COMFORT_MINUS_2,
                    default=data.get(CONF_TEMP_COMFORT_MINUS_2, DEFAULT_TEMP_COMFORT_MINUS_2),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=13, max=23, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Optional(
                    CONF_TEMP_ECO,
                    default=data.get(CONF_TEMP_ECO, DEFAULT_TEMP_ECO),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=10, max=20, step=0.5, mode=NumberSelectorMode.SLIDER
                    )
                ),
                vol.Optional(
                    CONF_SEASON,
                    default=data.get(CONF_SEASON, SEASON_AUTUMN),
                ): SelectSelector(
                    SelectSelectorConfig(
                        options=[
                            {"label": "Hiver", "value": SEASON_WINTER},
                            {"label": "Printemps", "value": SEASON_SPRING},
                            {"label": "Été", "value": SEASON_SUMMER},
                            {"label": "Automne", "value": SEASON_AUTUMN},
                        ],
                        mode=SelectSelectorMode.DROPDOWN,
                    )
                ),
            }
        )

        return self.async_show_form(step_id="init", data_schema=options_schema)
