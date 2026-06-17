# 🚀 SAP rfc Extractor

## 📖 Présentation du projet

**SAP Extractor** est un pipeline d'ingénierie de données ultra-rapide permettant d'extraire des tables physiques depuis un ERP SAP (via la fonction `RFC_READ_TABLE`) et de les sauvegarder au format compressé `.parquet`.

Conçu selon les principes de l'**Architecture Hexagonale (Ports & Adaptateurs)**, le cœur de l'application utilise **Polars** pour traiter les données en streaming sans jamais saturer la RAM.
Le moteur métier est totalement agnostique de la connexion réseau et supporte le "swap" à chaud entre deux connecteurs :

1. **Adaptateur Java (SAP JCo 3.1)** : Approche industrielle recommandée. Utilise une JVM encapsulée via `JPype`. Zéro compilation.
2. **Adaptateur C Natif (pyRFC)** : Approche bas niveau utilisant le SDK C NetWeaver de SAP.


---

## 🚀 Démarrage Rapide

1. Clonez ce dépôt.
2. Installez les dépendances Python via `uv` :
   ```bash
   # Installation standard de Polars et JPype (pour l'adaptateur Java)
   uv sync

   # SI ET SEULEMENT SI vous avez configuré le SDK C (Option 2)
   # (pyRFC étant décommissionné de PyPI, il faut forcer la version yanked 3.3.1)
   uv add pyrfc==3.3.1
4. initialisez votre fichier `.env` (non versionné / `.gitignore`)
5. renseignez vous sur le fonctionnement de la cli
   ```bash
   uv run main.py --help
   ```
   ![cli_help](./cli_help.png)
6. lancez un export
   ```bash
   uv run main.py MARA
   uv run main.py KNA1 --output-dir ./data/exports
   uv run main.py VBAK --output-dir ./data/exports --connector pyrfc
   uv run main.py VBAK -o .data/exports -c pyrfc
   ```

---

## 🛠️ Prérequis Globaux

- **uv** (Package manager Python ultra-rapide).
- **Un compte SAP S-User** valide pour accéder au portail de téléchargement SAP (Software Downloads).
- choisir l'adapteur rfc SAP
  - java jco
    - récupérer le `sapjco3.jar`
    - avoir java d'installé
  - pyrfc
    - récupérer `SAP NetWeaver RFC SDK 7.50`
      compiler C local se basant sur le SDK natif de SAP

---

## 🔌 Option 1 : Installation pour l'Adaptateur Java JCo (Recommandé)

Cette méthode est la plus fiable car elle repose sur un connecteur pré-compilé par SAP, insensible aux caprices de l'OS.

### 1. Environnement Java
Votre machine hôte doit disposer d'un environnement Java (JRE ou JDK) en version **8, 11, 17 ou 21**.
*⚠️ Attention : La version de Java (64-bit) doit impérativement correspondre à l'architecture de votre version de Python (64-bit).*

### 2. Téléchargement de SAP JCo 3.1
1. Connectez-vous au portail SAP avec votre S-User.
2. Téléchargez **SAP Java Connector 3.1** correspondant à l'OS de votre machine hôte (Windows x64 ou Linux x86_64).
3. Décompressez l'archive. Vous aurez besoin de deux fichiers :
   - `sapjco3.jar` (La librairie Java)
   - `libsapjco3.so` (Linux) OU `sapjco3.dll` (Windows) (La librairie native C d'accompagnement).

### 3. (Windows Uniquement) Visual C++
Si vous êtes sous Windows, SAP JCo nécessite les librairies *Microsoft Visual Studio 2017-2022 C/C++ runtime* installées sur le système hôte.

*Note : Les chemins vers le `.jar` et la librairie native sont ensuite injectés dynamiquement dans le fichier de configuration `main.py` de l'application.*

---

## 🔌 Option 2 : Installation pour l'Adaptateur pyRFC (Avancé)

Cette méthode est complexe car `pyRFC` n'est qu'une coquille vide Python. Elle nécessite de compiler du C en local en se basant sur le SDK natif de SAP.

### 1. Téléchargement du SAP NW RFC SDK
1. Connectez-vous au portail SAP avec votre S-User.
2. Téléchargez **SAP NetWeaver RFC SDK 7.50**.
3. Extrayez l'archive (`.SAR` ou `.zip`) dans un dossier de votre machine (ex: `/usr/local/sap/nwrfcsdk` ou `C:\SAP\nwrfcsdk`).

### 2. Variables d'environnement (Compilation)
Pour que `uv` puisse compiler la librairie Python, vous devez définir la variable contenant le chemin du SDK :
- **Linux** : `export SAPNWRFC_HOME="/usr/local/sap/nwrfcsdk"`
- **Windows** : `$env:SAPNWRFC_HOME="C:\SAP\nwrfcsdk"`

### 3. Linker de l'OS (Exécution)
Le système d'exploitation doit savoir où se trouvent les librairies natives (`.so` ou `.dll`) lors de l'exécution du script Python.
- **Linux** :
  1. Créez un fichier `/etc/ld.so.conf.d/nwrfcsdk.conf`.
  2. Ajoutez-y le chemin vers le dossier `lib` : `/usr/local/sap/nwrfcsdk/lib`.
  3. Lancez la commande `sudo ldconfig`.
- **Windows** :
  Ajoutez `C:\SAP\nwrfcsdk\lib` à votre variable d'environnement système `PATH`.
