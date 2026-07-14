# Amenaza probabilística por viento de ciclones tropicales en el Caribe

[English version](README.md)

Flujo de trabajo reproducible para generar mapas nacionales de amenaza por viento de ciclones tropicales en el Caribe y países adyacentes mediante **CLIMADA**, **IBTrACS**, trayectorias sintéticas y centroides derivados de **LitPop**.

## Alcance

El repositorio estima **amenaza por viento**, expresada como la velocidad máxima del **viento sostenido durante 1 minuto a 10 m sobre el terreno**, en metros por segundo, para períodos de retorno seleccionados. No calcula daños físicos, pérdidas económicas, población afectada ni el riesgo total por ciclones tropicales.

El flujo de trabajo:

1. descarga trayectorias históricas del Atlántico Norte desde IBTrACS;
2. estima variables faltantes cuando CLIMADA lo permite;
3. interpola las trayectorias a un paso temporal común;
4. genera trayectorias sintéticas mediante perturbación de trayectorias históricas;
5. crea centroides nacionales a partir de las ubicaciones de LitPop;
6. calcula los campos de viento con CLIMADA;
7. estima intensidades locales de excedencia para períodos de retorno seleccionados; y
8. exporta un GeoTIFF por país y período de retorno.

## Configuración científica representada en los archivos fuente

- Proveedor IBTrACS: `usa`
- Cuenca: Atlántico Norte (`NA`)
- Período histórico: 1950–2024
- Paso temporal: 0.5 horas
- Trayectorias sintéticas por trayectoria histórica: 50
- Modelo de viento: `H08`, definido explícitamente
- Sistema de referencia de salida: EPSG:4326
- Unidades: m/s
- País de ejemplo: San Cristóbal y Nieves (`KNA`)
- Resolución de ejemplo: 33.2 segundos de arco
- Períodos de retorno configurables: 1–1000 años

El notebook original reportó 1,204 trayectorias históricas y 61,404 trayectorias históricas más sintéticas. Para reproducir exactamente ese catálogo se requiere la misma versión de IBTrACS, de CLIMADA, de los parámetros y del estado aleatorio. Véase [Reproducibilidad](docs/reproducibility.md).

## Estructura del repositorio

```text
.
├── config/                     Configuraciones de ejecución
├── data/                       Notas sobre datos; no se versionan datos brutos
├── docs/                       Metodología, reproducibilidad y publicación
├── notebooks/                  Notebook didáctico
├── outputs/                    Resultados generados, excluidos de Git
├── src/                        Código Python reutilizable
├── tests/                      Pruebas ligeras de validación
├── CITATION.cff                Metadatos de citación
├── environment.yml             Ambiente reproducible Conda/Mamba
└── README_es.md
```

## Instalación

Se recomienda Miniforge/Mamba porque CLIMADA utiliza dependencias científicas y geoespaciales.

```bash
mamba env create -f environment.yml
mamba activate caribbean-tc-wind-hazard
```

Registrar el ambiente como kernel de Jupyter:

```bash
python -m ipykernel install --user \
  --name caribbean-tc-wind-hazard \
  --display-name "Python (Caribbean TC Wind Hazard)"
```

## Ejecutar el ejemplo

Desde la carpeta raíz:

```bash
python src/tc_wind_hazard.py --config config/example_kna.yml
```

También puede abrirse:

```text
notebooks/01_generate_tc_wind_hazard.ipynb
```

La primera ejecución puede descargar IBTrACS, LitPop y datos auxiliares de población, luces nocturnas y geometrías utilizados por CLIMADA. El tiempo de cálculo y el almacenamiento pueden ser considerables.

## Ejecutar varios países

Revise `config/caribbean_region.yml`, confirme cada código ISO3 y resolución, y ejecute:

```bash
python src/tc_wind_hazard.py --config config/caribbean_region.yml
```

Los países se procesan secuencialmente para reducir la presión sobre la memoria.

## Resultados

Los GeoTIFF se escriben en:

```text
outputs/hazard_maps_per_country/<ISO3>/tc_wind_intensity_rp<PR>.tif
```

Cada ráster incluye metadatos sobre país, período de retorno, modelo de viento, unidades, período de promediación y método de excedencia.

Los rásteres, datos descargados y archivos intermedios grandes se excluyen deliberadamente de Git. Véase [Disponibilidad de datos](data/README.md).

## Decisiones metodológicas importantes

La configuración explicita decisiones que estaban implícitas en el notebook original:

- `wind_model: H08`
- `intensity_threshold_ms: 17.5`
- `local_exceedance_method: interpolate`
- `log_frequency: true`
- `log_intensity: true`
- `random_seed: 42`

La semilla `42` es una **nueva decisión para hacer reproducibles las ejecuciones futuras**. No demuestra la reproducción exacta de la corrida original, que no registró semilla.

El método de excedencia predeterminado es `interpolate`, que coincide con el valor por defecto de CLIMADA. Dependiendo del conjunto local de eventos, períodos de retorno fuera del rango soportado pueden producir `NaN`. Cambiar a `extrapolate`, `extrapolate_constant` o `stepfunction` es una decisión científica que debe justificarse y documentarse.

## Limitaciones

Entre las principales limitaciones se encuentran:

- incertidumbre en las observaciones históricas de trayectoria e intensidad;
- incertidumbre por la estimación de variables faltantes de IBTrACS;
- las trayectorias sintéticas no representan todas las fuentes de incertidumbre;
- el modelo paramétrico simplifica la estructura del ciclón y los efectos del terreno;
- las ubicaciones de LitPop usadas como centroides pueden no coincidir exactamente con límites administrativos;
- los resultados dependen de las versiones de datos y software, semilla, resolución espacial y método de excedencia;
- la amenaza por viento es solo un componente del riesgo y no incluye precipitación, inundación fluvial, marejada, exposición ni vulnerabilidad.

Véanse [Metodología](docs/methodology_es.md) y [Revisión técnica previa a la publicación](docs/technical_review_before_release_es.md).

## Citación

Utilice la opción **Cite this repository** de GitHub, generada a partir de [CITATION.cff](CITATION.cff). Antes de la primera versión pública deben completarse la URL, versión, fecha de publicación, ORCID, afiliación y licencia.

## Licencia y estado de publicación

**No se ha asignado deliberadamente una licencia.** Antes de hacer público el repositorio debe confirmarse la titularidad y autorización de publicación del código, informe, logotipos, figuras, mapas, resultados derivados y productos elaborados para un empleador o cliente.

Revise [Decisión de licencia pendiente](LICENSE_DECISION_REQUIRED.md) y la [guía paso a paso](docs/github_publication_step_by_step_es.md).

## Reconocimientos

Este trabajo utiliza CLIMADA e IBTrACS. Agregue reconocimientos institucionales solo cuando el texto y la autorización hayan sido confirmados con la organización o el proyecto correspondiente.
