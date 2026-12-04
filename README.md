# Amenaza por viento de ciclones tropicales en el Caribe: mapas probabilísticos por país con CLIMADA

Flujo de trabajo en Python para generar mapas nacionales de amenaza por viento de ciclones tropicales en el Caribe y países adyacentes mediante **CLIMADA**, trayectorias históricas de **IBTrACS**, trayectorias sintéticas y centroides derivados de **LitPop**. Para cada país y período de retorno seleccionado, la herramienta exporta un GeoTIFF con la velocidad máxima del viento sostenido durante 1 minuto a 10 m sobre el terreno, en m/s.

La documentación completa, en español e inglés, está disponible en el [sitio de documentación](https://joseafitoria0704.github.io/caribbean-tropical-cyclone-wind-hazard/).

---

# ✨ Descripción

La herramienta estima únicamente **amenaza por viento**. No calcula daños físicos, pérdidas económicas, población afectada ni el riesgo total por ciclones tropicales, y no incluye precipitación, inundación fluvial ni marejada ciclónica.

Todos los parámetros de una corrida se definen en un archivo YAML de la carpeta `config/`; no es necesario editar el código. El flujo:

1. descarga trayectorias históricas de IBTrACS para la cuenca y el período configurados, estimando las variables faltantes cuando CLIMADA lo permite;
2. interpola las trayectorias a un paso temporal común;
3. genera trayectorias sintéticas mediante perturbación de las trayectorias históricas;
4. crea centroides de cálculo para cada país a partir de las ubicaciones de LitPop;
5. calcula los campos de viento con el modelo paramétrico configurado;
6. estima la intensidad local de excedencia para cada período de retorno; y
7. exporta un GeoTIFF por país y período de retorno, junto con un archivo de metadatos de la corrida.

Los países se procesan de forma secuencial para reducir el uso de memoria. Si un país falla, el error se registra y la corrida continúa con el siguiente.

## Módulos

| Módulo | Descripción |
| --- | --- |
| `src/tc_wind_hazard.py` | Punto de entrada. Lee y valida la configuración, genera las trayectorias, calcula la amenaza por país y exporta los resultados |
| `src/check_environment.py` | Muestra las versiones de Python y de los paquetes relevantes para la reproducibilidad |
| `config/example_kna.yml` | Configuración de ejemplo para un país: San Cristóbal y Nieves (`KNA`) |
| `config/caribbean_region.yml` | Configuración para 24 países del Caribe y zonas adyacentes |
| `notebooks/01_generate_tc_wind_hazard.ipynb` | Notebook didáctico que llama al código de `src/` |

---

# 📁 Estructura del repositorio

```
/
├── src/
│   ├── tc_wind_hazard.py           punto de entrada
│   └── check_environment.py        versiones del entorno
├── config/
│   ├── example_kna.yml             ejemplo de un país (KNA)
│   └── caribbean_region.yml        configuración regional (24 países)
├── notebooks/
│   └── 01_generate_tc_wind_hazard.ipynb
├── docs/                           sitio de documentación (MkDocs, español e inglés)
├── outputs/                        resultados (se crea al ejecutar; no se versiona)
├── environment.yml                 ambiente Conda/Mamba
├── mkdocs.yml                      configuración del sitio de documentación
└── requirements-docs.txt           dependencias para construir el sitio
```

---

# ⚙️ Prerrequisitos

Python 3.11 y CLIMADA 6.1.0, con las dependencias definidas en `environment.yml`. Se recomienda Miniforge/Mamba, porque CLIMADA utiliza dependencias científicas y geoespaciales.

Instalación:

```bash
mamba env create -f environment.yml
mamba activate caribbean-tc-wind-hazard
```

Para usar el notebook, registre el ambiente como kernel de Jupyter:

```bash
python -m ipykernel install --user \
  --name caribbean-tc-wind-hazard \
  --display-name "Python (Caribbean TC Wind Hazard)"
```

Para verificar las versiones instaladas:

```bash
python src/check_environment.py
```

---

# 🚀 Uso

Desde la carpeta raíz del repositorio, ejecute el ejemplo de un país:

```bash
python src/tc_wind_hazard.py --config config/example_kna.yml
```

Para varios países, revise en `config/caribbean_region.yml` cada código ISO3 y su resolución, y ejecute:

```bash
python src/tc_wind_hazard.py --config config/caribbean_region.yml
```

Opcionalmente puede indicarse el nivel de registro: `--log-level DEBUG`, `INFO` (predeterminado), `WARNING` o `ERROR`.

También puede usarse el notebook `notebooks/01_generate_tc_wind_hazard.ipynb`; la celda que ejecuta el flujo está comentada para que la configuración se revise antes de correrla.

CLIMADA obtiene durante la ejecución los datos de IBTrACS y los datos auxiliares que usa LitPop (población, luces nocturnas y geometrías). Consulte en la documentación de CLIMADA los requisitos de descarga de cada conjunto de datos. El tiempo de cálculo y el almacenamiento pueden ser considerables, porque el catálogo contiene decenas de miles de eventos.

## Archivos de entrada

El único insumo es el archivo de configuración YAML que se pasa con `--config`. Debe contener las secciones siguientes:

| Sección | Claves | Descripción |
| --- | --- | --- |
| `project` | `output_dir` | Carpeta de salida. Si es relativa, se interpreta respecto de la raíz del repositorio |
| `tracks` | `provider`, `basin`, `start_year`, `end_year`, `timestep_hours`, `synthetic_tracks_per_historical`, `random_seed` | Descarga de IBTrACS, interpolación y trayectorias sintéticas. `random_seed` fija la semilla de NumPy antes de generar las trayectorias |
| `hazard` | `wind_model`, `intensity_threshold_ms`, `max_memory_gb`, `local_exceedance_method`, `log_frequency`, `log_intensity`, `bin_decimals`, `return_periods` | Modelo de viento (`H1980`, `H08`, `H10` o `ER11`), umbral de intensidad en m/s y cálculo de la intensidad de excedencia (`interpolate`, `extrapolate`, `extrapolate_constant` o `stepfunction`) |
| `exposure` | `financial_mode` | Modo financiero de LitPop usado para crear los centroides |
| `countries` | `iso3`, `name`, `resolution_arcsec` | Países a procesar y resolución espacial en segundos de arco |

Las dos configuraciones incluidas usan el proveedor `usa`, la cuenca del Atlántico Norte (`NA`), el período 1950–2024, un paso de 0,5 horas, 50 trayectorias sintéticas por trayectoria histórica, el modelo `H08`, un umbral de 17,5 m/s y el método `interpolate` con interpolación logarítmica en frecuencia e intensidad.

El método `interpolate` puede producir `NaN` en períodos de retorno fuera del rango soportado por los eventos locales. Cambiarlo es una decisión científica que debe documentarse (véase la [metodología](docs/methodology.md)).

## Archivos de salida

| Archivo | Contenido |
| --- | --- |
| `<output_dir>/<ISO3>/tc_wind_intensity_rp<PR>.tif` | Intensidad de excedencia del viento (m/s) para el período de retorno `<PR>`. GeoTIFF de una banda, `float32`, EPSG:4326, NoData `-9999`, compresión DEFLATE. Incluye como metadatos el país, el período de retorno, el modelo de viento, las unidades, la definición del viento, el método de excedencia y el umbral de intensidad |
| `<output_dir>/run_metadata_<fecha>.json` | Metadatos de la corrida: fecha, archivo de configuración y su SHA-256, versiones de Python y paquetes, número de trayectorias históricas y totales, parámetros, y estado de cada país (archivos exportados o error) |

Con las configuraciones incluidas, `<output_dir>` es `outputs/hazard_maps_per_country`. Los resultados no se versionan en Git.

---

# 📐 Descripción de módulos

## src/tc_wind_hazard.py

**`load_config(path)`**
Lee el archivo YAML y valida que existan las secciones requeridas, que el modelo de viento y el método de excedencia sean válidos, que los períodos de retorno y las resoluciones sean positivos y que los países tengan códigos ISO3.

**`build_tracks(config)`**
Descarga las trayectorias históricas de IBTrACS con `TCTracks.from_ibtracs_netcdf` (con estimación de variables faltantes), las interpola al paso temporal configurado y genera las trayectorias sintéticas con `calc_perturbed_trajectories`. Devuelve las trayectorias y el número de trayectorias históricas.

**`create_centroids(country_iso3, resolution_arcsec, financial_mode)`**
Crea una exposición LitPop del país y usa sus ubicaciones como centroides de cálculo. Los valores monetarios de LitPop no se utilizan.

**`export_return_period_rasters(hazard, country_iso3, output_dir, hazard_cfg)`**
Calcula la intensidad local de excedencia con `local_exceedance_intensity`, convierte los puntos en una malla regular y escribe un GeoTIFF por período de retorno.

**`write_run_metadata(...)`**
Escribe el archivo `run_metadata_<fecha>.json` con la información de la corrida.

**`run(config_path)`**
Ejecuta el flujo completo: genera las trayectorias una sola vez y, para cada país, crea los centroides, calcula el viento con `TropCyclone.from_tracks` y exporta los resultados.

---

# 🧑‍🍳 Autores

Maria Carolina Rogelis Prada.

Este trabajo utiliza CLIMADA e IBTrACS.

La herramienta se distribuye bajo la licencia de software de código abierto del BID; consulte [LICENSE.md](LICENSE.md). Para proponer mejoras o reportar errores, abra un *issue* en este repositorio.

---

## Limitación de responsabilidades

El BID no será responsable, bajo circunstancia alguna, de daño ni indemnización, moral o patrimonial; directo o indirecto; accesorio o especial; o por vía de consecuencia, previsto o imprevisto, que pudiese surgir:

i. Bajo cualquier teoría de responsabilidad, ya sea por contrato, infracción de derechos de propiedad intelectual, negligencia o bajo cualquier otra teoría; y/o

ii. A raíz del uso de la Herramienta Digital, incluyendo, pero sin limitación de potenciales defectos en la Herramienta Digital, o la pérdida o inexactitud de los datos de cualquier tipo. Lo anterior incluye los gastos o daños asociados a fallas de comunicación y/o fallas de funcionamiento de computadoras, vinculados con la utilización de la Herramienta Digital.


## Acknowledgments / Reconocimientos

**Copyright © [2026]. Inter-American Development Bank ("IDB"). Authorized Use.**  
The procedures and results obtained based on the execution of this software are those programmed by the developers and do not necessarily reflect the views of the IDB, its Board of Executive Directors or the countries it represents.

**Copyright © [2026]. Banco Interamericano de Desarrollo ("BID"). Uso Autorizado.**  
Los procedimientos y resultados obtenidos con la ejecución de este software son los programados por los desarrolladores y no reflejan necesariamente las opiniones del BID, su Directorio Ejecutivo ni los países que representa.

### Support and Usage Documentation / Documentación de Soporte y Uso

**Copyright © [2026]. Inter-American Development Bank ("IDB").** The Support and Usage Documentation is licensed under the Creative Commons License CC-BY 4.0 license. The opinions expressed in the Support and Usage Documentation are those of its authors and do not necessarily reflect the opinions of the IDB, its Board of Executive Directors, or the countries it represents.

**Copyright © [2026]. Banco Interamericano de Desarrollo (BID).** La Documentación de Soporte y Uso está licenciada bajo la licencia Creative Commons CC-BY 4.0. Las opiniones expresadas en la Documentación de Soporte y Uso son las de sus autores y no reflejan necesariamente las opiniones del BID, su Directorio Ejecutivo ni los países que representa.
