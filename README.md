# SMART PARKING — Intelligent Parking Management System

Application Python de gestion de parking avec caméra, détection de véhicules,
OCR, pointage entrée/sortie et base de données SQLite.

## 1. Prérequis
- Windows 10/11
- Python 3.10 à 3.12 recommandé
- Webcam intégrée ou USB
- Connexion Internet au premier lancement pour télécharger les modèles IA

## 2. Installation

Ouvrir le dossier dans VS Code, puis dans le terminal :

```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si l'installation de PyTorch pose problème, consulter le guide officiel :
https://pytorch.org/get-started/locally/

## 3. Lancer l'application

```bash
python main.py
```

Au premier démarrage, YOLO peut télécharger `yolov8n.pt`. EasyOCR peut aussi
télécharger ses fichiers de langue lors de la première lecture OCR.

## 4. Utilisation
1. Cliquer sur **Démarrer caméra**.
2. La détection YOLO encadre les véhicules reconnus.
3. Cliquer sur **Lire la plaque (OCR)**.
4. Vérifier et corriger le numéro reconnu si nécessaire.
5. Cliquer sur **ENTRÉE** pour enregistrer l'arrivée.
6. À la sortie, lire/saisir la même plaque puis cliquer sur **SORTIE**.
7. La durée est calculée automatiquement et l'historique est actualisé.

## 5. Base de données
La base `parking.db` est créée automatiquement dans le dossier du projet.
Elle contient les pointages, heures d'entrée/sortie, durée et statut.

## 6. Limites techniques importantes
- YOLOv8n pré-entraîné détecte les véhicules (classes COCO), mais ne localise
  pas les plaques d'immatriculation.
- EasyOCR est un OCR généraliste. La lecture des plaques tunisiennes dépend
  de la qualité, de l'angle, de l'éclairage et de la résolution.
- Pour une reconnaissance robuste, il faut ajouter un modèle spécialisé de
  détection de plaques entraîné sur des images tunisiennes, puis régler l'OCR
  sur le format local.
- Le bouton OCR propose une lecture indicative ; l'utilisateur doit vérifier
  le résultat avant le pointage.
- Les statistiques de capacité utilisent une capacité d'exemple de 50 places.

## 7. Structure
- `main.py` : interface Tkinter et orchestration
- `vision.py` : caméra, détection YOLO et OCR
- `database.py` : stockage et calcul du pointage
- `requirements.txt` : dépendances Python
- `parking.db` : créée automatiquement à l'exécution
