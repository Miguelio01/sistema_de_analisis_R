# Diccionario de Métricas Operacionales - Rappi

Este documento contiene la definición oficial de las métricas utilizadas en el Sistema de Análisis de Operaciones.

## Métricas de Usuario y Adopción
- **% PRO Users Who Breakeven**: Porcentaje de usuarios con suscripción Pro cuyo valor generado (compras, comisiones) ha cubierto el costo total de su membresía.
- **Pro Adoption**: Porcentaje de usuarios totales de Rappi que cuentan con una suscripción Pro activa.
- **Turbo Adoption**: Porcentaje de usuarios que realizan compras a través del servicio Turbo (entrega ultra-rápida) en zonas con disponibilidad.
- **MLTV Top Verticals Adoption**: Porcentaje de usuarios que han adoptado y realizado órdenes en verticales clave (Restaurantes, Súper, Farmacia, Licores).

## Métricas de Calidad y Servicio
- **Perfect Orders**: Órdenes que se completaron sin cancelaciones, sin defectos y sin demoras. Es el principal KPI de satisfacción.
- **% Restaurants Sessions With Optimal Assortment**: Porcentaje de sesiones de usuario que mostraron un mínimo de 40 restaurantes disponibles, garantizando variedad.
- **Gross Profit UE**: Margen bruto de ganancia normalizado por el total de órdenes.

## Métricas de Embudo (Funnel) y Conversión
- **Lead Penetration**: Relación de tiendas habilitadas frente al total de prospectos (leads) identificados. Fórmula: `Tiendas Habilitadas / (Prospectos + Habilitadas + Salidas)`.
- **Non-Pro PTC > OP**: Tasa de conversión de usuarios No-Pro desde el paso "Proceed to Checkout" hasta "Order Placed".
- **Restaurants SS > ATC CVR**: Conversión en la vertical de restaurantes desde "Select Store" hasta "Add to Cart".
- **Restaurants SST > SS CVR**: Porcentaje de usuarios que, tras seleccionar la categoría Restaurantes o Súper, proceden a elegir una tienda específica.
- **Retail SST > SS CVR**: Porcentaje de usuarios que, tras seleccionar Supermercados, eligen una tienda específica.

## Métricas de Eficiencia Económica
- **Restaurants Markdowns / GMV**: Relación entre los descuentos totales aplicados en restaurantes y el valor bruto de la mercancía (GMV).
[[00_MASTER_INDEX]]
