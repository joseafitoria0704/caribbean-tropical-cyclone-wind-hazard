# Metodología

## 1. Objetivo

Generar capas probabilísticas de amenaza por viento de ciclones tropicales para países del Caribe y zonas adyacentes mediante CLIMADA. La intensidad corresponde a la velocidad máxima del viento sostenido durante 1 minuto a 10 m sobre el terreno, expresada en m/s.

## 2. Datos de trayectorias

El flujo usa IBTrACS versión 4 a través de `TCTracks.from_ibtracs_netcdf`, con el proveedor `usa`, la cuenca `NA` y el período 1950–2024. La opción `estimate_missing=True` permite completar variables faltantes según los procedimientos implementados por CLIMADA.

Para una reproducción científica debe registrarse:

- fecha de descarga del archivo IBTrACS;
- nombre y versión exacta del archivo;
- suma de verificación SHA-256;
- número de trayectorias históricas aceptadas;
- eventos descartados y motivo;
- versión exacta de CLIMADA.

## 3. Interpolación y trayectorias sintéticas

Las trayectorias se interpolan a intervalos de 0.5 horas. Posteriormente se generan 50 trayectorias sintéticas por trayectoria histórica mediante `calc_perturbed_trajectories`.

El notebook fuente produjo:

- 1,204 trayectorias históricas;
- 61,404 trayectorias históricas más sintéticas.

La generación sintética es estocástica. El repositorio define una semilla para corridas futuras, pero esa semilla no estaba documentada en la corrida original.

## 4. Centroides

Se genera una exposición LitPop por país y se utilizan sus ubicaciones como centroides de cálculo. En este proyecto, los valores monetarios de LitPop no se usan para calcular pérdidas: LitPop define la distribución espacial de puntos donde se estima el viento.

La resolución es configurable por país. Las categorías documentadas en el informe fuente fueron aproximadamente 1, 2 y 3 km.

## 5. Modelo de viento

El repositorio fija explícitamente `wind_model: H08`, que es el valor predeterminado de la versión documentada de CLIMADA. H08 utiliza el perfil de Holland con la estimación del parámetro B de Holland (2008).

CLIMADA calcula, para cada evento y centroide, la velocidad máxima del viento sostenido durante 1 minuto a 10 m. El umbral predeterminado de intensidad es 17.5 m/s; valores inferiores se almacenan como cero en el objeto de amenaza.

## 6. Frecuencia e intensidad de excedencia

Para cada centroide se ordenan las intensidades y se acumulan las frecuencias de los eventos. La intensidad asociada a un período de retorno se estima mediante `local_exceedance_intensity`.

La configuración por defecto usa:

- `method: interpolate`;
- interpolación logarítmica en frecuencia;
- interpolación logarítmica en intensidad;
- sin agrupación decimal de intensidades.

Con `interpolate`, CLIMADA devuelve `NaN` cuando un período de retorno está fuera del rango local soportado. Cualquier uso de extrapolación debe justificarse mediante análisis de sensibilidad.

## 7. Exportación

Cada período de retorno se exporta como GeoTIFF:

- CRS: EPSG:4326;
- tipo: `float32`;
- NoData: `-9999`;
- compresión: DEFLATE;
- una banda de intensidad de viento en m/s.

## 8. Control de calidad mínimo

Antes de publicar resultados deben verificarse:

1. número de trayectorias históricas y sintéticas;
2. advertencias de IBTrACS y eventos descartados;
3. cobertura espacial de centroides;
4. porcentaje de celdas NoData por período de retorno;
5. valores mínimos, medios y máximos;
6. continuidad espacial y artefactos de borde;
7. consistencia con eventos históricos conocidos;
8. sensibilidad a resolución, modelo de viento y método de excedencia;
9. consistencia entre informe, código, configuración y metadatos de ejecución.

## 9. Alcance y limitaciones

El producto representa únicamente amenaza por viento. No incluye marejada ciclónica, precipitación, inundación, deslizamientos, exposición, vulnerabilidad ni pérdidas. El modelo paramétrico y las trayectorias sintéticas simplifican procesos físicos complejos, y LitPop puede no coincidir exactamente con límites administrativos detallados.
