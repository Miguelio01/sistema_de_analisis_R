import pandas as pd
from typing import Dict, List
from src.infrastructure.ai_engine import AIEngine

class InsightService:
    def __init__(self, df: pd.DataFrame, ai_engine: AIEngine):
        self.df = df
        self.ai_engine = ai_engine

    def generate_executive_summary(self) -> str:
        """Genera un reporte ejecutivo estructurado basado en los 4 pilares del caso técnico."""
        
        prompt = """
        Genera un REPORTE EJECUTIVO DE OPERACIONES para la semana L0W. 
        Tu objetivo es analizar el dataframe 'df' y el contexto de Obsidian para producir un informe de alta gerencia.
        
        El reporte debe estar estructurado OBLIGATORIAMENTE en estas 4 secciones:
        
        1. ANOMALÍAS: Identifica zonas con cambios drásticos (>10% de deterioro o mejora) entre L1W y L0W.
        2. TENDENCIAS PREOCUPANTES: Identifica métricas en deterioro consistente durante las últimas 3 semanas (ej: L2W > L1W > L0W).
        3. BENCHMARKING: Compara el performance de zonas similares (ej. Wealthy vs Non-Wealthy o mismo País) que tengan resultados divergentes.
        4. CORRELACIONES Y OPORTUNIDADES: Encuentra relaciones entre métricas (ej. ¿El bajo Lead Penetration afecta el Perfect Order?) y da 3 recomendaciones accionables.
        
        REGLAS:
        - Usa tablas Markdown para mostrar los datos de las anomalías y tendencias.
        - Responde en Español.
        - Sé crítico y analítico.
        """
        
        # El motor de IA (Agente Pandas) se encargará de calcular todo esto
        answer, _, _, _ = self.ai_engine.query(prompt)
        return answer

    def get_weekly_highlights(self) -> List[Dict]:
        """Identifica hitos cuantitativos rápidos usando lógica directa de Pandas."""
        highlights = []
        
        try:
            # Hito: Zonas con Perfect Order > 90%
            if 'METRIC' in self.df.columns and 'L0W' in self.df.columns:
                perfect_mask = (self.df['METRIC'] == 'Perfect Orders') & (self.df['L0W'] > 0.90)
                perfect_count = len(self.df[perfect_mask])
                if perfect_count > 0:
                    highlights.append({
                        "title": "Calidad Operacional",
                        "description": f"{perfect_count} zonas mantienen un Perfect Order superior al 90%.",
                        "type": "success"
                    })
                
                # Hito: Alerta de caída en Lead Penetration
                lead_mask = (self.df['METRIC'] == 'Lead Penetration')
                lead_df = self.df[lead_mask].copy()
                if not lead_df.empty:
                    lead_df['drop'] = lead_df['L1W'] - lead_df['L0W']
                    critical_drops = lead_df[lead_df['drop'] > 0.05]
                    if not critical_drops.empty:
                        highlights.append({
                            "title": "Alerta de Penetración",
                            "description": f"Se detectó una caída crítica de Lead Penetration en {len(critical_drops)} zonas.",
                            "type": "alert"
                        })
        except Exception as e:
            print(f"[ERROR] Fallo al generar highlights: {e}")
            
        return highlights
