# Amenaza por viento de ciclones tropicales en el Caribe

Flujo de trabajo reproducible para generar mapas nacionales de amenaza por viento de ciclones tropicales en el Caribe y países adyacentes mediante **CLIMADA**, **IBTrACS**, trayectorias sintéticas y centroides derivados de **LitPop**.

## Alcance

La herramienta estima **amenaza por viento**, expresada como la velocidad máxima del **viento sostenido durante 1 minuto a 10 m sobre el terreno**, en metros por segundo, para períodos de retorno seleccionados. No calcula daños físicos, pérdidas económicas, población afectada ni el riesgo total por ciclones tropicales.

El flujo de trabajo:

1. descarga trayectorias históricas desde IBTrACS;
2. estima variables faltantes cuando CLIMADA lo permite;
3. interpola las trayectorias a un paso temporal común;
4. genera trayectorias sintéticas mediante perturbación de trayectorias históricas;
5. crea centroides nacionales a partir de las ubicaciones de LitPop;
6. calcula los campos de viento con CLIMADA;
7. estima intensidades locales de excedencia para períodos de retorno seleccionados; y
8. exporta un GeoTIFF por país y período de retorno.

## Configuración incluida

Las configuraciones de `config/` usan:

- proveedor IBTrACS: `usa`;
- cuenca: Atlántico Norte (`NA`);
- período histórico: 1950–2024;
- paso temporal: 0,5 horas;
- trayectorias sintéticas por trayectoria histórica: 50;
- modelo de viento: `H08`;
- umbral de intensidad: 17,5 m/s;
- método de excedencia: `interpolate`, con interpolación logarítmica en frecuencia e intensidad;
- semilla aleatoria: `42`.

El ejemplo de un país (`config/example_kna.yml`) corresponde a San Cristóbal y Nieves (`KNA`) con una resolución de 33,2 segundos de arco y períodos de retorno de 1 a 1000 años. La configuración regional (`config/caribbean_region.yml`) incluye 24 países con resoluciones de 33,2, 60 y 90 segundos de arco y períodos de retorno de 5 a 500 años.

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

También puede abrirse el notebook `notebooks/01_generate_tc_wind_hazard.ipynb`.

CLIMADA obtiene durante la ejecución los datos de IBTrACS y los datos auxiliares de población, luces nocturnas y geometrías que usa LitPop; consulte en la documentación de CLIMADA los requisitos de descarga de cada conjunto. El tiempo de cálculo y el almacenamiento pueden ser considerables.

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

Cada ráster incluye metadatos sobre país, período de retorno, modelo de viento, unidades, definición del viento, método de excedencia y umbral de intensidad. Cada corrida escribe además `run_metadata_<fecha>.json` con la configuración, las versiones del software y el estado de cada país.

Los rásteres, los datos descargados y los archivos intermedios se excluyen de Git.

## Decisiones metodológicas importantes

La configuración hace explícitas las siguientes decisiones:

- `wind_model: H08`
- `intensity_threshold_ms: 17.5`
- `local_exceedance_method: interpolate`
- `log_frequency: true`
- `log_intensity: true`
- `random_seed: 42`

El método de excedencia predeterminado es `interpolate`, que coincide con el valor por defecto de CLIMADA. Dependiendo del conjunto local de eventos, períodos de retorno fuera del rango soportado pueden producir `NaN`. Cambiar a `extrapolate`, `extrapolate_constant` o `stepfunction` es una decisión científica que debe justificarse y documentarse.

## Limitaciones

Entre las principales limitaciones se encuentran:

- incertidumbre en las observaciones históricas de trayectoria e intensidad;
- incertidumbre por la estimación de variables faltantes de IBTrACS;
- las trayectorias sintéticas no representan todas las fuentes de incertidumbre;
- el modelo paramétrico simplifica la estructura del ciclón y los efectos del terreno;
- las ubicaciones de LitPop usadas como centroides pueden no coincidir exactamente con límites administrativos;
- los resultados dependen de las versiones de datos y software, la semilla, la resolución espacial y el método de excedencia;
- la amenaza por viento es solo un componente del riesgo y no incluye precipitación, inundación fluvial, marejada, exposición ni vulnerabilidad.

Véanse [Metodología](methodology.md) y [Reproducibilidad](reproducibility.md).

## Licencia

El código se distribuye bajo la licencia de software de código abierto del BID y la documentación bajo la licencia CC-BY 4.0; consulte el archivo `LICENSE.md` del repositorio.

## Reconocimientos

Este trabajo utiliza CLIMADA e IBTrACS.
