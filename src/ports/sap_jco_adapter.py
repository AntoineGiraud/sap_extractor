import os
import jpype
from typing import Dict, List, Iterator, Optional
from ..application.sap_port import SAPExtractorPort

class SAPJCoAdapter(SAPExtractorPort):
    """
    L'Adaptateur pour SAP JCo 3 (Via JPype et la JVM Java).
    Respecte à 100% l'interface SAPExtractorPort.
    """

    def __init__(self, dest_name: str, config: Dict[str, str], jar_path: str, native_lib_path: str):
        self.dest_name = dest_name
        self.config = config
        self.jar_path = jar_path
        self.native_lib_path = native_lib_path
        self._dest_file = f"{self.dest_name}.jcoDestination"

    def __enter__(self):
        # 1. Démarrage de la JVM si nécessaire
        if not jpype.isJVMStarted():
            jpype.startJVM(
                jpype.getDefaultJVMPath(),
                f"-Djava.class.path={self.jar_path}",
                f"-Djava.library.path={self.native_lib_path}"
            )

        # 2. Écriture du fichier de configuration requis par JCo
        with open(self._dest_file, 'w') as f:
            for key, value in self.config.items():
                f.write(f"jco.client.{key}={value}\n")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # 3. Nettoyage du fichier de configuration à la fermeture du bloc 'with'
        if os.path.exists(self._dest_file):
            os.remove(self._dest_file)

    def get_table_columns(self, table_name: str) -> List[Dict[str, str]]:
        from com.sap.conn.jco import JCoDestinationManager

        destination = JCoDestinationManager.getDestination(self.dest_name)
        function = destination.getRepository().getFunction("RFC_READ_TABLE")

        function.getImportParameterList().setValue("QUERY_TABLE", table_name)
        function.getImportParameterList().setValue("ROWCOUNT", 0) # Mode dictionnaire de données

        function.execute(destination)

        fields_table = function.getTableParameterList().getTable("FIELDS")
        columns_info = []

        for i in range(fields_table.getNumRows()):
            fields_table.setRow(i)
            columns_info.append({
                "FIELDNAME": str(fields_table.getString("FIELDNAME")).strip(),
                "TYPE": str(fields_table.getString("TYPE")).strip(),
                "LENGTH": str(fields_table.getString("LENGTH")).strip(),
                "FIELDTEXT": str(fields_table.getString("FIELDTEXT")).strip()
            })

        return columns_info

    def extract_table(self, table_name: str, columns: Optional[List[str]] = None, delimiter: str = "|") -> Iterator[Dict[str, str]]:
        from com.sap.conn.jco import JCoDestinationManager

        # Auto-découverte des colonnes si non fournies
        if not columns:
            columns_metadata = self.get_table_columns(table_name)
            columns = [col["FIELDNAME"] for col in columns_metadata]

        destination = JCoDestinationManager.getDestination(self.dest_name)
        function = destination.getRepository().getFunction("RFC_READ_TABLE")

        function.getImportParameterList().setValue("QUERY_TABLE", table_name)
        function.getImportParameterList().setValue("DELIMITER", delimiter)

        # Injection des colonnes cibles dans la table FIELDS de SAP
        fields_table = function.getTableParameterList().getTable("FIELDS")
        for col in columns:
            fields_table.appendRow()
            fields_table.setValue("FIELDNAME", col)

        # Appel RFC Synchrone
        function.execute(destination)

        # Stream des lignes (Générateur)
        data_table = function.getTableParameterList().getTable("DATA")
        for i in range(data_table.getNumRows()):
            data_table.setRow(i)
            raw_line = str(data_table.getString("WA"))

            # Parsing et nettoyage
            values = [v.strip() for v in raw_line.split(delimiter)]

            # Mapping clé-valeur (Nom_Colonne -> Valeur)
            yield dict(zip(columns, values + [""] * (len(columns) - len(values))))