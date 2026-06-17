from pathlib import Path
from typing import Annotated
import typer

from src.config import settings
from src.adapters.extract_sap_table import extract_sap_table

# Initialisation de l'application Typer
app = typer.Typer(
    help="🚀 CLI pour extraire des tables SAP au format .parquet",
    add_completion=False, # Désactive la génération de scripts de complétion automatique pour alléger
)

@app.command()
def export(
    table_name: Annotated[
        str,
        typer.Argument(help="Le nom technique de la table SAP à exporter (ex: MARA, VBAK).")
    ],
    connector: Annotated[
        str,
        typer.Option("--connector", "-c", help="Le connecteur à utiliser : 'java' ou 'pyrfc'.")
    ] = settings.SAP_CONNECTOR_TYPE, # On utilise la valeur du .env comme valeur par défaut
    output_dir: Annotated[
        Path,
        typer.Option("--output-dir", "-o", help="Le dossier de destination du fichier Parquet.")
    ] = Path("/output"),
):
    """
    Exécute l'extraction d'une table SAP et la convertit en Parquet.
    """
    # 1. Normalisation des entrées
    table_name = table_name.upper()
    connector_type = connector.upper()

    # 2. Préparation des identifiants SAP (issus du .env sécurisé)
    sap_credentials = {
        "ashost": settings.SAP_ASHOST,
        "sysnr":  settings.SAP_SYSNR,
        "client": settings.SAP_CLIENT,
        "user":   settings.SAP_USER,
        "passwd": settings.SAP_PASSWD,
    }

    # 3. Choix et instanciation de l'adaptateur hexagonal
    if connector_type == "JAVA":
        from src.ports.sap_jco_adapter import SAPJCoAdapter
        typer.echo("ℹ️ Initialisation de l'adaptateur SAP via Java JCo...")
        extracteur = SAPJCoAdapter(
            dest_name="SAP_CLI_DEST",
            config=sap_credentials,
            jar_path=settings.SAP_JAR_PATH,
            native_lib_path=settings.SAP_NATIVE_LIB_PATH
        )

    elif connector_type == "PYRFC":
        from src.ports.sap_pyrfc_adapter import SAPPyRFCAdapter
        typer.echo("ℹ️ Initialisation de l'adaptateur SAP via pyRFC...")
        extracteur = SAPPyRFCAdapter(config=sap_credentials)

    else:
        typer.secho(f"❌ Erreur : Type de connecteur '{connector}' inconnu. Utilisez 'java' ou 'pyrfc'.", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    # 4. Construction du chemin du fichier final
    # Assure que le dossier de sortie existe (comme /output)
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        typer.secho(f"❌ Impossible de créer ou d'accéder au dossier {output_dir}: {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)

    output_parquet = output_dir / f"sap_{table_name.lower()}.parquet"

    # 5. Déclenchement du cas d'usage Polars
    try:
        extract_sap_table(
            extractor=extracteur,
            table_name=table_name,
            output_parquet=str(output_parquet)
        )
        typer.secho(f"✨ Succès ! Table {table_name} exportée dans {output_parquet}", fg=typer.colors.GREEN)
    except Exception as e:
        typer.secho(f"💥 Le pipeline a échoué : {e}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()