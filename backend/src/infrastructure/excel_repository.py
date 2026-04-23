import pandas as pd
from typing import List, Dict
from src.domain.entities import OperationalZone, OperationalMetric, MetricValue

class ExcelRepository:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self._df = None

    def load_data(self) -> pd.DataFrame:
        if self._df is None:
            self._df = pd.read_excel(self.file_path)
        return self._df

    def get_metrics_catalog(self) -> List[str]:
        df = self.load_data()
        return df['METRIC'].unique().tolist()

    def get_zones_catalog(self) -> List[str]:
        df = self.load_data()
        return df['ZONE'].unique().tolist()

    def to_descriptive_documents(self) -> List[str]:
        """Convierte cada fila del Excel en una descripción textual para búsqueda vectorial."""
        df = self.load_data()
        docs = []
        
        # Identificar columnas de semanas (L0W, L1W, etc.)
        week_cols = [c for c in df.columns if 'W' in c and ('ROLL' not in c)]
        
        for _, row in df.iterrows():
            # Crear una frase descriptiva por cada métrica/zona/semana
            for week in week_cols:
                doc = (
                    f"En la semana {week}, en la zona {row['ZONE']} de la ciudad {row['CITY']} ({row['COUNTRY']}), "
                    f"la métrica {row['METRIC']} tuvo un valor de {row[week]}. "
                    f"Tipo de zona: {row['ZONE_TYPE']}. Priorización: {row['PRIORITIZATION']}."
                )
                docs.append(doc)
        return docs
