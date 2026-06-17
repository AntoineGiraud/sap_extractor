from abc import ABC, abstractmethod
from typing import Dict, List, Iterator, Optional

class SAPExtractorPort(ABC):
    """
    Le Port (Interface).
    JCo et pyRFC doivent implémenter ce contrat à la lettre.
    """
    @abstractmethod
    def __enter__(self):
        pass

    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb):
        pass

    @abstractmethod
    def get_table_columns(self, table_name: str) -> List[Dict[str, str]]:
        pass

    @abstractmethod
    def extract_table(self, table_name: str, columns: Optional[List[str]] = None, delimiter: str = "|") -> Iterator[Dict[str, str]]:
        pass