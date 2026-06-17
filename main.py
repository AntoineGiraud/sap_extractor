# main.py
import sys
from src.config import settings
from src.ports.sap_port import SAPExtractorPort
from src.application.extract_sap_table import extract_sap_table

def main():
    # 1. Préparation du dictionnaire de credentials pour SAP
    sap_credentials = {
        "ashost": settings.SAP_ASHOST,
        "sysnr":  settings.SAP_SYSNR,
        "client": settings.SAP_CLIENT,
        "user":   settings.SAP_USER,
        "passwd": settings.SAP_PASSWD,
    }

    # 2. Choix de l'adaptateur selon le .env
    connector_type = settings.SAP_CONNECTOR_TYPE.upper()

    if connector_type == "JAVA":
        from src.adapters.sap_jco_adapter import SAPJCoAdapter
        print("ℹ️ Initialisation de l'adaptateur SAP via Java JCo...")
        extracteur = SAPJCoAdapter(
            dest_name="SAP_ENV_DEST",
            config=sap_credentials,
            jar_path=settings.SAP_JAR_PATH,
            native_lib_path=settings.SAP_NATIVE_LIB_PATH
        )

    elif connector_type == "PYRFC":
        from src.adapters.sap_pyrfc_adapter import SAPPyRFCAdapter
        print("ℹ️ Initialisation de l'adaptateur SAP via pyRFC...")
        extracteur = SAPPyRFCAdapter(config=sap_credentials)

    else:
        print(f"❌ Erreur : Type de connecteur '{connector_type}' inconnu dans le .env")
        sys.exit(1)

    # 3. Lancement du Use Case (Pipeline Polars)
    extract_sap_table(
        extractor=extracteur,
        table_name="MARA",
        output_parquet="sap_mara.parquet"
    )

if __name__ == "__main__":
    main()