import polars as pl
from ..application.sap_port import SAPExtractorPort

def extract_sap_table(extractor: SAPExtractorPort, table_name: str, output_parquet: str):
    """
    Le cœur algorithmique de votre application.
    Il utilise Polars pour collecter le flux et figer le Parquet.
    """
    with extractor as client:
        print(f"🚀 [Architecture Hexagonale] Début de l'extraction de la table : {table_name}")

        # 1. On récupère le générateur de dictionnaires (JCo ou pyRFC)
        generateur_flux = client.extract_table(table_name)

        # 2. Polars avale le générateur de manière ultra-rapide
        print("⚡ Transfert du flux SAP vers le moteur Polars...")
        df = pl.from_dicts(generateur_flux)

        # 3. Écriture immédiate au format Parquet
        print(f"💾 Écriture du fichier Parquet final ({df.shape[0]} lignes)...")
        df.write_parquet(output_parquet, compression="snappy")

    print(f"✨ Terminé avec succès ! Fichier généré : {output_parquet}\n")