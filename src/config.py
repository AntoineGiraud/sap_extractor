# src/config.py
import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Pydantic va chercher ces variables dans l'environnement ou dans le fichier .env
    SAP_CONNECTOR_TYPE: str

    SAP_ASHOST: str
    SAP_SYSNR: str
    SAP_CLIENT: str
    SAP_USER: str
    SAP_PASSWD: str

    # On peut mettre des valeurs par défaut ou rendre des champs optionnels
    SAP_JAR_PATH: str = "./lib/sapjco3.jar"
    SAP_NATIVE_LIB_PATH: str = "./lib/"

    # Configuration de Pydantic pour lire le fichier .env principal
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore" # Ignore les autres variables d'environnement du système
    )

# On instancie les réglages une seule fois
settings = Settings()