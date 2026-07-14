# Revisión técnica previa a la publicación

## Hallazgos principales en los archivos suministrados

### 1. El notebook no era completamente reproducible

El notebook original no registraba:

- versión exacta de CLIMADA;
- versiones de dependencias;
- semilla aleatoria;
- versión o checksum del archivo IBTrACS;
- método explícito del modelo de viento;
- parámetros explícitos de `local_exceedance_intensity`;
- metadatos de la corrida.

El paquete generado corrige la mayor parte de estas omisiones para ejecuciones futuras.

### 2. El notebook ocultaba todas las advertencias

`warnings.filterwarnings('ignore')` puede ocultar información crítica. De hecho, la salida guardada advertía que el archivo IBTrACS en caché tenía más de 180 días y que varios eventos habían sido descartados por falta de valores válidos de viento o presión.

La versión pública no suprime advertencias globalmente.

### 3. Existía información local que no debe publicarse

La salida guardada contenía rutas absolutas de Windows con el nombre de usuario local. Esas salidas fueron eliminadas del notebook público.

El archivo Word también contiene metadatos internos de autor y modificación. No publique el DOCX original sin limpiar metadatos y confirmar autorización institucional.

### 4. Debe aclararse el modelo de Holland

El informe menciona Holland (1980), mientras que otra sección menciona Holland (2008). En CLIMADA, `TropCyclone.from_tracks` usa por defecto `H08`, definido como Holland 1980 con el parámetro B de Holland 2008.

El repositorio fija `H08` explícitamente y debe citar Holland (2008) en la documentación final.

### 5. Terminología del viento

La expresión “ráfaga máxima sostenida de 1 minuto” mezcla los conceptos de ráfaga y viento sostenido. La descripción técnicamente correcta para la salida de CLIMADA es:

> velocidad máxima del viento sostenido durante 1 minuto a 10 m sobre el terreno.

### 6. LitPop no convierte el análisis en una evaluación de riesgo

El código usa las ubicaciones de LitPop como centroides, pero no aplica funciones de vulnerabilidad ni calcula impactos. El producto es de amenaza, no de riesgo ni pérdidas.

### 7. El método de período de retorno debe explicitarse

El notebook usaba el valor por defecto `interpolate`. Este método puede producir `NaN` para períodos de retorno fuera del rango local de los eventos. Los mapas de 500 o 1000 años deben revisarse específicamente para identificar celdas sin estimación.

No debe cambiarse a extrapolación sin análisis de sensibilidad y justificación.

### 8. El catálogo exacto puede cambiar

La descarga automática de IBTrACS puede recuperar una versión más reciente y cambiar el número de eventos, las variables estimadas y los resultados. El conteo 61,404 solo es reproducible con el mismo conjunto de 1,204 trayectorias históricas.

### 9. El informe y el notebook no están totalmente alineados

El informe presenta principalmente períodos de retorno de 5 a 500 años, mientras que el notebook incluye períodos adicionales entre 1 y 1000 años. La versión pública debe explicar cuál lista corresponde al análisis oficial y cuál es únicamente configurable.

### 10. Se requiere autorización antes de publicar

El informe contiene identidad visual institucional y parece ser un producto elaborado en un contexto profesional. Antes de hacer público el repositorio deben confirmarse:

- titularidad del código;
- autorización del empleador o cliente;
- uso del logotipo;
- publicación de figuras y resultados;
- licencia aplicable;
- texto de descargo de responsabilidad;
- reconocimiento institucional.
