# Smart Thermostat AI for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-2.1.0-blue.svg)](https://github.com/gmau77/Smart-thermostat-AI)

Thermostat intelligent avec IA prédictive, apprentissage automatique et optimisation météorologique pour Home Assistant.

## 🌟 Fonctionnalités

### Intelligence Prédictive
- 🧠 **Apprentissage automatique** : Analyse l'historique HAOS (7-90 jours)
- 📊 **Calcul de confiance** : Score de prédiction de 0.0 à 1.0
- 🔄 **Ajustement dynamique** : Adaptation automatique selon la confiance
- 📅 **Distinction semaine/weekend** : Profils différents

### Modes Intelligents
- **Confort** : Présence détectée dans la pièce
- **Confort -1°C** : À la maison mais pas dans la pièce
- **Confort -2°C** : Retour du travail imminent
- **Éco/Absence** : Personne à la maison
- **Arrêt** : Mode manuel

### Optimisation Météorologique
- ☀️ **Gain solaire** : Optimisé pour exposition Sud
- 💨 **Effet du vent** : Moyenne + rafales
- ⛈️ **Détection tempête** : Boost automatique si rafales > 70 km/h
- 🚨 **Alertes Météo-France** : Intégration native
- 🌡️ **Multi-capteurs** : Température, humidité, radiation, vent

### Détection Avancée
- 🚪 **Fenêtres vs Portes** : Gestion différenciée (priorités et délais)
- 👥 **Géolocalisation** : Suivi des personnes
- 🏢 **Zones de travail** : Détection départ/retour travail
- 👀 **Présence humaine** : Capteurs ondes millimétriques

### Gestion Saisonnière
- 🍂 Automne / ❄️ Hiver / 🌸 Printemps / ☀️ Été
- 🤖 Détection automatique ou manuelle
- ⚙️ Chauffage actif uniquement si nécessaire

## 📦 Installation

### Méthode 1 : HACS (Recommandé)

1. Ouvrez HACS dans Home Assistant
2. Cliquez sur "Intégrations"
3. Cliquez sur les 3 points en haut à droite → "Dépôts personnalisés"
4. Ajoutez l'URL : `https://github.com/gmau77/Smart-thermostat-AI`
5. Catégorie : "Integration"
6. Recherchez "Smart Thermostat AI"
7. Cliquez sur "Télécharger"
8. Redémarrez Home Assistant

### Méthode 2 : Manuel

1. Téléchargez la dernière version depuis [Releases](https://github.com/gmau77/Smart-thermostat-AI/releases)
2. Décompressez dans `/config/custom_components/smart_thermostat/`
3. Redémarrez Home Assistant

## ⚙️ Configuration

1. Allez dans **Paramètres → Appareils et services**
2. Cliquez sur **+ Ajouter une intégration**
3. Recherchez **Smart Thermostat AI**
4. Suivez l'assistant en 7 étapes

### Étapes de configuration

#### 1. Configuration de base
- Nom de la pièce
- Entité du radiateur (climate)
- Capteur de température
- Capteur d'humidité (optionnel)

#### 2. Capteurs de détection
- Capteur de présence
- Capteurs de FENÊTRES (priorité haute)
- Capteurs de PORTES (priorité normale)

#### 3. Personnes et zones de travail
- Sélection des personnes à suivre
- Attribution d'une zone de travail par personne

#### 4. Données météorologiques
- Température extérieure
- Humidité extérieure
- Radiation solaire
- Vitesse du vent (moyenne)
- Rafales de vent (détection tempête)
- Direction du vent
- Alerte Météo-France

#### 5. Températures cibles
- Confort : 20°C (par défaut)
- Confort -1°C : 19°C
- Confort -2°C : 18°C
- Éco : 16°C
- Hystérésis : 0.3°C

#### 6. Délais et temporisations
- Fenêtre ouverte : 1 min (air extérieur direct)
- Porte ouverte : 5 min (circulation intérieure)
- Absence : 60 min avant mode Éco
- Temps min travail : 180 min (3h)
- Timeout retour : 30 min
- Apprentissage : 30 jours

#### 7. Saison
- Détection automatique (recommandé)
- Ou sélection manuelle

## 📊 Attributs exposés

```yaml
climate.bedroom_thermostat:
  # État de base
  current_temperature: 19.5
  target_temperature: 20.0
  preset_mode: comfort
  
  # Détection
  season: autumn
  window_open: false
  door_open: false
  presence_detected: true
  persons_home: ["person.john"]
  work_departure_detected: false
  
  # Météo et optimisation
  storm_detected: false
  weather_alert_active: false
  solar_gain: 1.2           # °C de gain solaire
  wind_effect: 0.8          # °C d'effet vent
  wind_average: 15.3        # km/h
  wind_gust: 28.7           # km/h
  outdoor_temperature: 8.5
  outdoor_humidity: 75
  
  # Apprentissage
  prediction_confidence: 0.78
  learning_data_points: 2847
  current_mode_reason: "Présence détectée dans la pièce"
```

## 🎯 Exemple d'utilisation

### Automatisation : Notification départ travail

```yaml
automation:
  - alias: "Notification retour du travail"
    trigger:
      - platform: state
        entity_id: climate.bedroom_thermostat
        attribute: work_departure_detected
        to: true
    action:
      - service: notify.mobile_app
        data:
          message: "{{ trigger.to_state.attributes.current_mode_reason }}"
```

### Carte Lovelace

```yaml
type: entities
entities:
  - entity: climate.bedroom_thermostat
  - type: attribute
    entity: climate.bedroom_thermostat
    attribute: prediction_confidence
    name: Confiance prédiction
  - type: attribute
    entity: climate.bedroom_thermostat
    attribute: storm_detected
    name: Tempête détectée
  - type: attribute
    entity: climate.bedroom_thermostat
    attribute: current_mode_reason
    name: Raison du mode
```

## 🐛 Dépannage

### Logs détaillés

Activez les logs dans `configuration.yaml` :

```yaml
logger:
  default: info
  logs:
    custom_components.smart_thermostat: debug
```

### Problèmes courants

**Le thermostat ne change pas de mode automatiquement**
- Vérifiez que le mode HVAC est sur **Auto**
- Consultez l'attribut `current_mode_reason`

**La confiance est toujours faible**
- Attendez quelques jours d'accumulation de données
- Vérifiez que les capteurs météo sont configurés
- Augmentez `learning_days` dans les options

**Le chauffage ne s'arrête pas quand je pars**
- Vérifiez la configuration des personnes et zones
- Vérifiez le délai d'absence (60 min par défaut)

## 📝 Changelog

### Version 2.1.0 (Novembre 2024)
- ✨ Gestion différenciée fenêtres vs portes
- ⛈️ Détection de tempête avec rafales
- 🚨 Intégration alerte Météo-France
- 🎨 Interface utilisateur améliorée
- 📊 Nouveaux attributs de monitoring

### Version 2.0.0 (Novembre 2024)
- 🎉 Version initiale
- 🧠 Apprentissage automatique avec historique HAOS
- 🌤️ Optimisation météorologique complète
- 👥 Géolocalisation et zones de travail
- 🍂 Gestion des saisons

## 🤝 Contributions

Les contributions sont les bienvenues ! N'hésitez pas à :
- 🐛 Signaler des bugs via [Issues](https://github.com/gmau77/Smart-thermostat-AI/issues)
- 💡 Proposer des fonctionnalités
- 🔧 Soumettre des Pull Requests

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour plus de détails.

Copyright (c) 2024 Michaël Abjean-Uguen  
Generated with assistance from Claude (Anthropic AI)

## 👤 Auteur

**Michaël Abjean-Uguen**
- GitHub: [@gmau77](https://github.com/gmau77)
- Code généré avec l'assistance de Claude (Anthropic AI)

## ⭐ Support

Si ce projet vous est utile, n'hésitez pas à lui donner une ⭐ sur GitHub !

## 🙏 Remerciements

- Communauté Home Assistant
- Projet Home Assistant
- Tous les contributeurs

---

**Développé avec ❤️ pour Home Assistant**
