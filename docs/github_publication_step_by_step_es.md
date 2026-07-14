# Guía paso a paso para publicar el proyecto en GitHub

## Parte A. Antes de abrir GitHub

### Paso 1. Trabajar primero como repositorio privado

La primera versión debe publicarse como **Private**. Solo debe cambiarse a **Public** después de confirmar titularidad, licencia, logotipos, informe, figuras y resultados.

### Paso 2. Revisar los archivos

Revise especialmente:

- `README_es.md`;
- `CITATION.cff`;
- `LICENSE_DECISION_REQUIRED.md`;
- `docs/technical_review_before_release_es.md`;
- `config/example_kna.yml`;
- `config/caribbean_region.yml`.

### Paso 3. Completar los campos pendientes

Defina:

- nombre definitivo del proyecto;
- autora o autores;
- ORCID;
- afiliación que puede mostrarse;
- año y versión;
- correo público, solo si desea publicarlo;
- reconocimiento institucional autorizado;
- descargo de responsabilidad;
- licencia del código;
- licencia del informe y productos.

### Paso 4. No subir todavía el DOCX original

El DOCX tiene metadatos internos y contiene identidad visual institucional. Primero:

1. confirme autorización;
2. corrija contenido técnico;
3. limpie propiedades y comentarios;
4. exporte una versión PDF accesible;
5. revise metadatos del PDF;
6. verifique que no contenga información confidencial.

## Parte B. Crear el repositorio en GitHub

### Opción recomendada: GitHub Desktop

1. Extraiga la carpeta `caribbean-tropical-cyclone-wind-hazard`.
2. Abra GitHub Desktop.
3. Seleccione **File > Add local repository**.
4. Seleccione la carpeta extraída.
5. Si GitHub Desktop indica que todavía no es un repositorio Git, use la opción para crearlo.
6. Escriba el resumen del primer cambio: `Initial private version`.
7. Pulse **Commit to main**.
8. Pulse **Publish repository**.
9. Use el nombre recomendado:
   `caribbean-tropical-cyclone-wind-hazard`
10. Descripción recomendada:
    `Reproducible CLIMADA workflow for probabilistic tropical-cyclone wind-hazard mapping in Caribbean countries.`
11. Mantenga marcada la opción **Keep this code private**.
12. Publique.

### Alternativa: terminal

Cree en GitHub un repositorio vacío y privado. No agregue README, licencia ni `.gitignore` desde la web porque ya existen localmente.

Desde la carpeta del proyecto:

```bash
git init
git branch -M main
git add .
git commit -m "Initial private version"
git remote add origin https://github.com/USUARIO/caribbean-tropical-cyclone-wind-hazard.git
git push -u origin main
```

## Parte C. Configurar la página del repositorio

### Descripción

```text
Reproducible CLIMADA workflow for probabilistic tropical-cyclone wind-hazard mapping in Caribbean countries.
```

### Temas sugeridos

```text
climada
tropical-cyclones
wind-hazard
caribbean
ibtracs
geospatial
disaster-risk
python
geotiff
probabilistic-hazard
```

### About

Active:

- Releases;
- Issues, si aceptará reportes;
- Discussions, solo si espera colaboración amplia.

No active GitHub Pages unless there is a specific documentation site.

## Parte D. Verificar la versión privada

1. Abra el README en GitHub y revise el formato.
2. Confirme que no aparecen rutas locales, correos internos ni archivos temporales.
3. Confirme que `outputs/` y datos grandes no fueron subidos.
4. Abra el notebook y revise que no tenga resultados ni rutas personales.
5. Revise la pestaña **Actions** y confirme que `Repository check` termina correctamente.
6. Ejecute localmente el ejemplo con un país.
7. Revise los GeoTIFF en QGIS.
8. Guarde el archivo `run_metadata_*.json`.
9. Compare resultados con la corrida anterior.
10. Documente cualquier diferencia.

## Parte E. Decidir la licencia

No haga público el proyecto hasta decidir la licencia con quien tenga los derechos.

Una estructura habitual, únicamente si está autorizada, es:

- código: MIT, BSD-3-Clause o GPL compatible con las obligaciones aplicables;
- documentación e informe: Creative Commons;
- datos y resultados: licencia separada según las fuentes y la institución.

No copie automáticamente la licencia de CLIMADA al código propio sin revisar las obligaciones y la forma en que se distribuye el trabajo.

## Parte F. Preparar la primera versión

1. Actualice `CITATION.cff`.
2. Actualice `CHANGELOG.md`.
3. Asigne una versión, por ejemplo `v0.1.0`.
4. Cree un tag:
   `git tag -a v0.1.0 -m "Initial research release"`
5. Publique el tag:
   `git push origin v0.1.0`
6. Cree un **GitHub Release**.
7. Describa:
   - alcance;
   - configuración;
   - datos;
   - limitaciones;
   - diferencias con el informe;
   - archivos disponibles;
   - checksums de productos externos.

## Parte G. Cambiar a público

Solo después de la aprobación:

1. **Settings > General**;
2. sección **Danger Zone**;
3. **Change repository visibility**;
4. cambiar de Private a Public;
5. verificar nuevamente README, licencia, cita, archivos y releases.

## Parte H. Rutina de trabajo futura

Para cada cambio:

```bash
git status
git add .
git commit -m "Describe the change clearly"
git push
```

Use ramas para cambios importantes:

```bash
git switch -c improve-return-period-analysis
```

Cuando el cambio esté revisado, cree un Pull Request y fusiónelo a `main`.
