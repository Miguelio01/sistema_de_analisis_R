import pandas as pd
import os
import re

def clean_filename(text):
    # Elimina caracteres prohibidos y limpia espacios
    return re.sub(r'[\\/*?:"<>|]', "_", str(text)).strip()

def migrate_excel_to_obsidian_full_graph():
    base_dir = "/Users/miguelio/Documents/GitHub/PruebasRappi/Sistema_de_Analisis/implementation/backend"
    vault_base_path = os.path.join(base_dir, "data/ingestion_vault/BD")
    excel_path = os.path.join(base_dir, "data/operations_data.xlsx")
    
    os.makedirs(vault_base_path, exist_ok=True)
    df = pd.read_excel(excel_path)
    week_cols = ['L8W_ROLL', 'L7W_ROLL', 'L6W_ROLL', 'L5W_ROLL', 'L4W_ROLL', 'L3W_ROLL', 'L2W_ROLL', 'L1W_ROLL', 'L0W_ROLL']

    print(f"🚀 Iniciando reconstrucción TOTAL del Grafo de Rappi...")

    # 0. Crear MASTER INDEX (La raíz del árbol)
    master_index_file = os.path.join(vault_base_path, "00_MASTER_INDEX.md")
    countries = sorted(df['COUNTRY'].unique())
    
    with open(master_index_file, "w", encoding="utf-8") as f:
        f.write("# 🏛 Master Index: Operaciones Rappi Global\n\n")
        f.write("## 🌍 Países en Operación\n")
        for country in countries:
            country_name = clean_filename(country)
            f.write(f"- [[INDEX_{country_name}|Rappi {country}]]\n")
        f.write("\n---\n#KnowledgeGraph #RappiGlobal")

    # 1. Crear Estructura de Países y Ciudades
    for country in countries:
        country_df = df[df['COUNTRY'] == country]
        country_name = clean_filename(country)
        country_file = os.path.join(vault_base_path, f"INDEX_{country_name}.md")
        
        # Archivo de País -> Conecta a Master y Ciudades
        with open(country_file, "w", encoding="utf-8") as f:
            f.write(f"# Índice de País: {country}\n\n")
            f.write(f"## 🔗 Jerarquía\n")
            f.write(f"- **Padre:** [[00_MASTER_INDEX|Master Index]]\n")
            f.write(f"- **Tags:** #Country/{country_name}\n\n")
            f.write(f"## 🏙 Ciudades Disponibles\n")
            
            cities = sorted(country_df['CITY'].unique())
            for city in cities:
                city_name = clean_filename(city)
                f.write(f"- [[INDEX_{country_name}_{city_name}|{city}]]\n")
                
                # Archivo de Ciudad -> Conecta a País y Zonas
                city_df = country_df[country_df['CITY'] == city]
                city_file = os.path.join(vault_base_path, f"INDEX_{country_name}_{city_name}.md")
                with open(city_file, "w", encoding="utf-8") as cf:
                    cf.write(f"# Análisis de Ciudad: {city} ({country})\n\n")
                    cf.write(f"## 📊 Conexiones\n")
                    cf.write(f"- **País:** [[INDEX_{country_name}|{country}]]\n")
                    cf.write(f"- **Tags:** #Country/{country_name} #City/{city_name}\n\n")
                    cf.write(f"## 📍 Zonas en {city}\n")
                    
                    zones_in_city = sorted(city_df['ZONE'].unique())
                    for zone in zones_in_city:
                        safe_zone = clean_filename(zone)
                        cf.write(f"- [[{country_name}_{city_name}_{safe_zone}|{zone}]]\n")

    # 2. Crear Archivos de Zona -> Conecta a Ciudad y País
    for _, row in df.drop_duplicates(subset=['COUNTRY', 'CITY', 'ZONE']).iterrows():
        country_name = clean_filename(row['COUNTRY'])
        city_name = clean_filename(row['CITY'])
        safe_zone = clean_filename(row['ZONE'])
        
        zone_df = df[(df['COUNTRY'] == row['COUNTRY']) & (df['CITY'] == row['CITY']) & (df['ZONE'] == row['ZONE'])]
        file_path = os.path.join(vault_base_path, f"{country_name}_{city_name}_{safe_zone}.md")
        
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"# Reporte de Zona: {row['ZONE']}\n\n")
            f.write(f"## 🔗 Jerarquía Operacional\n")
            f.write(f"- **Ciudad:** [[INDEX_{country_name}_{city_name}|{row['CITY']}]]\n")
            f.write(f"- **País:** [[INDEX_{country_name}|{row['COUNTRY']}]]\n")
            f.write(f"- **Tags:** #Country/{country_name} #City/{city_name} #ZoneType/{clean_filename(row['ZONE_TYPE'])}\n\n")
            
            f.write(f"## 📈 Histórico de Métricas (L8W a L0W)\n")
            headers = " | ".join([c.replace("_ROLL", "") for c in week_cols])
            f.write(f"| Métrica | {headers} |\n")
            f.write(f"| :--- | {' | '.join([':---'] * len(week_cols))} |\n")
            
            for _, m_row in zone_df.iterrows():
                vals = []
                for col in week_cols:
                    val = m_row[col]
                    vals.append(f"{val:.4f}" if isinstance(val, float) else str(val))
                f.write(f"| {m_row['METRIC']} | {' | '.join(vals)} |\n")

    print(f"✅ ¡GRAFO COMPLETO! Se han creado todos los índices y reportes perfectamente conectados.")

if __name__ == "__main__":
    migrate_excel_to_obsidian_full_graph()
