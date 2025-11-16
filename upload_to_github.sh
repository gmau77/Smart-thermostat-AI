#!/bin/bash
#
# Script d'upload automatique vers GitHub
# Smart Thermostat AI - Version 2.1.0
#

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║     Smart Thermostat AI - Upload GitHub Automatique          ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Couleurs
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
REPO_NAME="Smart-thermostat-AI"
GITHUB_USERNAME="gmau77"
REPO_URL="https://github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"

# Vérifications préalables
echo -e "${YELLOW}📋 Vérifications préalables...${NC}"
echo ""

# 1. Vérifier que Git est installé
if ! command -v git &> /dev/null; then
    echo -e "${RED}❌ Git n'est pas installé !${NC}"
    echo "Installez Git avec : sudo apt-get install git"
    exit 1
fi
echo -e "${GREEN}✅ Git installé${NC}"

# 2. Vérifier qu'on est dans le bon répertoire
if [ ! -f "manifest.json" ]; then
    echo -e "${RED}❌ Fichier manifest.json introuvable !${NC}"
    echo "Assurez-vous d'être dans le répertoire smart_thermostat/"
    exit 1
fi
echo -e "${GREEN}✅ Fichiers de l'intégration présents${NC}"

echo ""
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${YELLOW}⚠️  IMPORTANT : Créez d'abord le repository sur GitHub.com${NC}"
echo -e "${YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo "1. Allez sur https://github.com/new"
echo "2. Repository name : ${REPO_NAME}"
echo "3. Description : Thermostat intelligent avec IA prédictive pour Home Assistant"
echo "4. Public (recommandé) ou Private"
echo "5. NE COCHEZ PAS 'Add a README file'"
echo "6. NE COCHEZ PAS 'Add .gitignore'"
echo "7. License : MIT (déjà incluse)"
echo "8. Cliquez sur 'Create repository'"
echo ""
read -p "Appuyez sur ENTRÉE quand c'est fait..."

echo ""
echo -e "${YELLOW}🔐 Configuration Git...${NC}"
echo ""

# Demander les informations Git
read -p "Votre nom complet (pour les commits) : " GIT_NAME
read -p "Votre email GitHub : " GIT_EMAIL

# Configurer Git localement
git config --global user.name "$GIT_NAME"
git config --global user.email "$GIT_EMAIL"

echo -e "${GREEN}✅ Configuration Git terminée${NC}"
echo ""

# Initialiser le repository Git
echo -e "${YELLOW}📦 Initialisation du repository...${NC}"

if [ -d ".git" ]; then
    echo -e "${YELLOW}⚠️  Repository Git déjà initialisé, suppression...${NC}"
    rm -rf .git
fi

git init
echo -e "${GREEN}✅ Repository initialisé${NC}"

# Ajouter tous les fichiers
echo ""
echo -e "${YELLOW}📝 Ajout des fichiers...${NC}"
git add .
echo -e "${GREEN}✅ Fichiers ajoutés${NC}"

# Premier commit
echo ""
echo -e "${YELLOW}💾 Premier commit...${NC}"
git commit -m "🎉 Initial commit - Smart Thermostat AI v2.1.0

Features:
- 🧠 Machine learning with HAOS history
- 📊 Prediction confidence scoring
- 🌤️ Weather optimization (solar gain, wind, storm detection)
- 🚨 Météo-France alert integration
- 🚪 Window vs door differentiation
- 👥 Geolocation and work zones
- 🍂 Seasonal management
- 📱 Modern configuration flow"

echo -e "${GREEN}✅ Commit créé${NC}"

# Renommer la branche en main
echo ""
echo -e "${YELLOW}🌿 Renommage de la branche en 'main'...${NC}"
git branch -M main
echo -e "${GREEN}✅ Branche renommée${NC}"

# Ajouter le remote
echo ""
echo -e "${YELLOW}🔗 Connexion au repository GitHub...${NC}"
git remote add origin $REPO_URL
echo -e "${GREEN}✅ Remote ajouté${NC}"

# Push vers GitHub
echo ""
echo -e "${YELLOW}🚀 Upload vers GitHub...${NC}"
echo ""
echo -e "${YELLOW}Vous allez être invité à entrer vos identifiants GitHub.${NC}"
echo -e "${YELLOW}Si vous avez l'authentification 2FA, utilisez un Personal Access Token.${NC}"
echo ""
read -p "Appuyez sur ENTRÉE pour continuer..."

git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║           ✅ SUCCÈS ! Repository créé sur GitHub !            ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${GREEN}🎉 Votre intégration est maintenant disponible sur :${NC}"
    echo -e "${GREEN}   👉 https://github.com/${GITHUB_USERNAME}/${REPO_NAME}${NC}"
    echo ""
    echo -e "${YELLOW}📋 Prochaines étapes :${NC}"
    echo ""
    echo "1. Allez sur votre repository GitHub"
    echo "2. Vérifiez que tous les fichiers sont présents"
    echo "3. Créez une Release (optionnel) :"
    echo "   - Allez dans 'Releases' → 'Create a new release'"
    echo "   - Tag : v2.1.0"
    echo "   - Title : Version 2.1.0"
    echo "   - Description : Copiez depuis CHANGELOG_v2.1.txt"
    echo ""
    echo "4. Pour HACS (optionnel) :"
    echo "   - Attendez ~1h que GitHub indexe le repo"
    echo "   - Ajoutez comme dépôt personnalisé dans HACS"
    echo ""
    echo -e "${GREEN}Bon partage ! 🚀${NC}"
else
    echo ""
    echo -e "${RED}╔═══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║              ❌ ERREUR lors de l'upload !                     ║${NC}"
    echo -e "${RED}╚═══════════════════════════════════════════════════════════════╝${NC}"
    echo ""
    echo -e "${YELLOW}Solutions possibles :${NC}"
    echo ""
    echo "1. Vérifiez que le repository existe bien sur GitHub.com"
    echo "2. Vérifiez vos identifiants GitHub"
    echo "3. Si vous avez 2FA, créez un Personal Access Token :"
    echo "   - https://github.com/settings/tokens"
    echo "   - Utilisez le token comme mot de passe"
    echo ""
    echo "Puis relancez ce script."
fi
