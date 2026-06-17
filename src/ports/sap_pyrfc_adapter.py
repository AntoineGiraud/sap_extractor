from pyrfc import Connection
from typing import Dict, List, Iterator, Optional
from ..application.sap_port import SAPExtractorPort

class SAPPyRFCAdapter(SAPExtractorPort):
    """
    L'Adaptateur pour pyRFC (Liaison C native SAP NW RFC SDK).
    """
    def __init__(self, config: Dict[str, str]):
        self.config = config
        self.conn = None

    def __enter__(self):
        # Connexion native
        self.conn = Connection(**self.config)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            self.conn.close()

    def get_table_columns(self, table_name: str) -> List[Dict[str, str]]:
        # Appel à blanc (ROWCOUNT=0) pour avoir les métadonnées
        result = self.conn.call('RFC_READ_TABLE', QUERY_TABLE=table_name, ROWCOUNT=0)

        columns_info = []
        # En pyrfc, TABLES['FIELDS'] est déjà une liste de dictionnaires Python !
        for field in result.get('FIELDS', []):
            columns_info.append({
                "FIELDNAME": field['FIELDNAME'].strip(),
                "TYPE": field['TYPE'].strip(),
                "LENGTH": field['LENGTH'].strip(),
                "FIELDTEXT": field['FIELDTEXT'].strip()
            })
        return columns_info

    def extract_table(self, table_name: str, columns: Optional[List[str]] = None, delimiter: str = "|") -> Iterator[Dict[str, str]]:
        if not columns:
            columns_metadata = self.get_table_columns(table_name)
            columns = [col["FIELDNAME"] for col in columns_metadata]

        # Préparation du paramètre FIELDS pour pyrfc
        fields_param = [{'FIELDNAME': col} for col in columns]

        # Appel synchrone de la fonction
        result = self.conn.call(
            'RFC_READ_TABLE',
            QUERY_TABLE=table_name,
            DELIMITER=delimiter,
            FIELDS=fields_param
        )

        # Respect du contrat de streaming (Yield)
        for entry in result.get('DATA', []):
            raw_line = entry['WA']
            values = [v.strip() for v in raw_line.split(delimiter)]
            yield dict(zip(columns, values + [""] * (len(columns) - len(values))))