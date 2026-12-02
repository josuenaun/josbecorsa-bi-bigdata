# Arquitectura Integrada de Business Intelligence y Big Data — JOSBECORSA

> **Proyecto Final — Base de Datos Avanzadas y Big Data (NRC 26046)**  
> **Institución:** Universidad Privada del Norte (UPN) — Facultad de Ingeniería, Carrera de Ingeniería de Sistemas Computacionales  
> **Periodo Lectivo:** 2026-2 (Lima, Perú)  
> **Docente:** Chavez Bardales, Victor Isaac  
> **Empresa:** Comercializadora y Acopiadora de Palta **JOSBECORSA** (RUC: `20612766135`)  
> **Repositorio Oficial:** [https://github.com/josuenaun/josbecorsa-bi-bigdata](https://github.com/josuenaun/josbecorsa-bi-bigdata)

---

## 👥 Equipo de Desarrollo

| Integrante | Rol Principal | Responsabilidad Técnica | Participación |
| :--- | :--- | :--- | :---: |
| **Agurto García, Josué Naún** | Líder del Equipo / BI & ETL | Base transaccional `JOSBECORSA_OLTP`, pipeline SSIS (`Package.dtsx`), Data Mart `JOSBECORSA_DM` y experimentos `EXP06`-`EXP07` | **100% (25%)** |
| **Vargas Bendezú, Ángel Matthew** | Especialista NoSQL | Capa documental en MongoDB Atlas (`josbecorsa_nosql`), indexación masiva, cumplimiento Ley N.° 29733 (`OE-04`) y experimentos `EXP01`–`EXP02` | **100% (25%)** |
| **Huangal Flores, Antony Jamir** | Especialista Big Data | Solución en Databricks (`Unity Catalog`, `PySpark`, `Delta Lake`, `Databricks SQL` & `Genie`) y experimentos `EXP03`–`EXP04`-`EXP05` | **100% (25%)** |
| **Moreno Manrique, Diego Armando** | Especialista Analítica BI | Modelo tabular DAX y dashboard gerencial de 4 vistas en Power BI (`JOSBECORSA_Dashboard Final.pbix`) y experimentos `EXP08` | **100% (25%)** |

---

## 📌 Descripción y Problemática Empresarial

Durante el periodo **2024–2026**, **JOSBECORSA** acumuló **3,321,549 registros operativos crudos** distribuidos en 11 hojas (`7,400` lotes acopiados en 16 provincias, `1,039,999` jabas plásticas y `1,048,575` líneas de venta por kilogramo en 4 variedades: *Hass, Fuerte, Nabal, Villacampa* y 7 calidades). La ausencia de integración analítica generó **cuatro brechas críticas**:

1. **Merma física no controlada (`5.16%`):** De `24,277,775.41 kg` acopiados en campo (`23.34 kg/jaba`), solo se liquidaron `23,023,951.48 kg`, acumulando una pérdida de **`1,253,823.93 kg`**.
2. **Dispersión de costos logísticos (~5x):** El gasto logístico total alcanzó **`S/ 6,030,034.31`** (`88.04%` flete y `11.96%` estiba), variando desde **`S/ 0.11/kg`** en Lima (Huaral) hasta **`S/ 0.52/kg`** en Cajamarca (Jaén).
3. **Castigo de precio por calidad:** El precio promedio cae desde **`S/ 5.75/kg`** (1era) hasta **`S/ 3.09/kg`** (Manchada), proviniendo el `31.46%` de los ingresos de calidades secundarias.
4. **Dependencia comercial y contingencia:** El **`95.93%`** de la facturación depende de *Hass* (`54.89%`) y *Fuerte* (`41.05%`), y **`2,306,274.62 kg`** se derivan al punto *Contingencia Tía/Amiga* (`S/ 4.46/kg` vs. `S/ 5.64/kg` en *Cámara de frío*) dentro de una cartera de `2,186` clientes.

---

## 🏗️ Arquitectura Integrada (BI + Big Data / NoSQL)

La solución implementa una **arquitectura de dos carriles** para separar la operación transaccional/financiera del procesamiento analítico masivo:

### 1. Carril BI Clásico (Relacional)
- **Capa OLTP (`JOSBECORSA_OLTP` — SQL Server 2022):** Catálogos maestros, acopio por lote/jaba, liquidación de transporte/estiba y ventas estrictas por kilogramo con procedimientos almacenados (`usp_RegistrarVentaKilo`, `usp_RegistrarInboundLoteTransaccional`), triggers DML de control de precios (`trg_AuditarYControlarPrecioKilo`, bloqueo > 30%) y triggers DDL (`trg_PrevencionDropTable`).
- **Pipeline ETL (`SSIS — Package.dtsx`):** Limpieza idempotente (`SQL_Limpiar_Tablas_Staging`), desduplicación activa (`Sort` con *Remove rows with duplicate sort values*), estandarización de tipos (`Data Conversion` Unicode a ANSI) y carga atómica (`OLE DB Fast Load`).
- **Data Mart (`JOSBECORSA_DM` — Modelo Estrella Kimball):** 2 tablas de hechos (`FACT_VENTAS`, `FACT_LOGISTICA`) y 5 dimensiones (`DIM_TIEMPO`, `DIM_UBICACION`, `DIM_PALTA`, `DIM_CLIENTE`, `DIM_LOTE`).
- **Explotación Analítica (`Power BI Desktop`):** Modelo tabular OLAP con medidas DAX y 4 vistas ejecutivas (*Carátula*, *Progreso de Ventas*, *Logística y Pérdidas* y *Variedad y Mercados*).

### 2. Carril Big Data (Distribuido & NoSQL)
- **Capa NoSQL (`MongoDB Atlas — josbecorsa_nosql`):** Almacenamiento flexible BSON para telemetría de sensores de frío, incidencias de ruta y colecciones masivas de hasta `3,000,000` documentos con índices compuestos y pseudonimización (`id_cliente`).
- **Gobernanza e Ingesta (`Databricks Unity Catalog`):** Volúmenes administrados (`/Volumes/workspace/josbecorsa/...`) alojando el libro Excel de 11 hojas y los 7 CSV del modelo estrella.
- **Procesamiento Distribuido (`Apache Spark / PySpark`):** Lectura distribuida (`spark.read`), EDA (`.describe()`, `.count()`), limpieza (`filter`, `na.fill`), validación automática mediante aserciones (`assert`) y escritura atómica.
- **Almacenamiento y Consulta (`Delta Lake + Databricks SQL + Genie`):** 7 tablas gestionadas en formato Delta Lake optimizadas con `OPTIMIZE ... ZORDER BY (id_lote, id_tiempo)`, conectadas a 6 visualizaciones ejecutivas y consultas en lenguaje natural con **Databricks Genie**.

---

## 🛠️ Requisitos Previos y Dependencias

`JOSBECORSA_Palta_2024_2026.xlsx` de `101.00 MB`).
- **Base de Datos Relacional:** Microsoft SQL Server 2022 + SQL Server Management Studio (SSMS v19+).
- **Entorno ETL:** Visual Studio 2022 con la extensión *SQL Server Integration Services Projects (SSIS)*.
- **Visualización BI:** Power BI Desktop (2025/2026).
- **Base de Datos NoSQL:** MongoDB Atlas / MongoDB Compass / `mongosh` y Python 3.10+ (`pymongo`, `pandas`).
- **Plataforma Big Data:** Databricks Workspace (Unity Catalog, PySpark, Delta Lake, Databricks SQL Serverless).
- **Hardware de Referencia (Reproducibilidad):** Laptop ASUS V16, Intel Core 7 240H, 16 GB RAM, 528 GB SSD, Windows 11.

---

## 🚀 Proceso de Replicación y Despliegue Paso a Paso

### Paso 0: Clonar el Repositorio con Git LFS
```powershell
git lfs install
git clone https://github.com/josuenaun/josbecorsa-bi-bigdata.git
cd josbecorsa-bi-bigdata
git lfs pull
```
> Verifica que `DATASET/JOSBECORSA_Palta_2024_2026.xlsx` se haya descargado completo (`~101 MB`) y contenga las 11 hojas operacionales intactas.

### Paso 1: Despliegue de la Capa Transaccional (`JOSBECORSA_OLTP`) en SSMS
1. Conéctese a su instancia local de SQL Server (`localhost`) en **SSMS**.
2. Ejecute en orden secuencial los scripts ubicados en `SQL_NOSQL_SPARK_NOTEBOOKS/`:
   - `01_schema_oltp.sql`: Crea la base de datos `JOSBECORSA_OLTP`, tablas maestras y transaccionales.
   - `02_automation_objects.sql`: Crea vistas (`vw_Resumen_Acopio_Jabas`), funciones escalares (`fu_CalcularCostoEstiba`) y procedimientos (`usp_RegistrarVentaKilo`).
   - `03_triggers_transactions.sql`: Activa `Log_Auditoria_Precios`, los triggers `trg_AuditarYControlarPrecioKilo` y `trg_PrevencionDropTable`, y el procedimiento transaccional `usp_RegistrarInboundLoteTransaccional`.

### Paso 2: Despliegue del Data Mart (`JOSBECORSA_DM`) en SSMS
1. Ejecute `SQL_NOSQL_SPARK_NOTEBOOKS/04_schema_dm.sql` para crear `JOSBECORSA_DM` con `FACT_VENTAS`, `FACT_LOGISTICA` y sus 5 dimensiones.
2. Ejecute `SQL_NOSQL_SPARK_NOTEBOOKS/05_etl_staging_dm.sql` para compilar `usp_Poblar_Dim_Tiempo` (calendario `2024–2026`) y los scripts de migración relacional.

### Paso 3: Ejecución del Pipeline ETL en Visual Studio (SSIS)
1. Descomprima `SSIS ETL/PROCESO ETL JOSBECORSA.zip` y abra la solución en **Visual Studio**.
2. En el panel **Connection Managers**, verifique que:
   - El origen Excel apunte a la ruta local de `DATASET/JOSBECORSA_Palta_2024_2026.xlsx`.
   - Las conexiones OLE DB apunten a su instancia local de `JOSBECORSA_OLTP` y `JOSBECORSA_DM`.
3. Ejecute `Package.dtsx` y confirme que todas las tareas del *Control Flow* (`SQL_Limpiar_Tablas_Staging`, flujos `DFT_*` y carga al Data Mart) finalicen en verde.

### Paso 4: Configuración y Escalamiento NoSQL (MongoDB Atlas)
1. Configure su clúster en **MongoDB Atlas** (o instancia local) y actualice la cadena de conexión en el script correspondiente.
2. Ejecute `SQL_NOSQL_SPARK_NOTEBOOKS/EXP02_nosql_mongodb_escalabilidad_700k_3m.py.py` (o `EXPERIMENTOS/EXP02/experimento2_volumen_mongodb.py`) para replicar la carga por lotes (`50,000` docs), la creación de índices compuestos y la medición de latencias (`700K` vs `3M` documentos).

### Paso 5: Despliegue Big Data en Databricks (PySpark + Delta Lake)
1. Cree el esquema `workspace.josbecorsa` (o `workspace.josbecorsaef`) y un volumen administrado en **Unity Catalog**; suba `DATASET/JOSBECORSA_Palta_2024_2026.xlsx` o los 7 CSV exportados del Data Mart.
2. Importe y ejecute los notebooks en `SQL_NOSQL_SPARK_NOTEBOOKS/`:
   - `EXP03_notebook_databricks_etl_700k_excel.ipynb` (prueba parcial `718,016` jabas).
   - `EXP03_notebook_databricks_etl_1m_excel.ipynb` (carga completa `1,048,575` ventas / `1,039,999` jabas / `7,400` lotes, con validaciones `assert`).
   - `EXP04_notebook_databricks_ingesta_delta.ipynb.ipynb` (persistencia en Delta Lake, `OPTIMIZE ... ZORDER BY` y 6 consultas analíticas `%sql`).

### Paso 6: Explotación Analítica en Power BI Desktop
1. Abra `POWER_BI/JOSBECORSA_Dashboard Final.pbix` en **Power BI Desktop**.
2. Vaya a **Transformar datos → Configuración de origen de datos** y actualice el servidor SQL a su instancia local (`localhost`).
3. Haga clic en **Aplicar cambios / Actualizar** para recalcular las medidas DAX.
4. *(Para replicar pruebas de rendimiento)* Limpie la caché en **Opciones → Carga de datos**, active **Ver → Analizador de rendimiento** y presione **Actualizar visualizaciones**.

### Paso 7: Verificación de Calidad y Pruebas (`TESTS/`)
- **T-01:** Validar que `usp_RegistrarVentaKilo` ejecute `ROLLBACK` ante incrementos de precio `> 30%`.
- **T-02:** Confirmar eliminación de `~10%` de duplicados mediante `Sort` en `Package.dtsx`.
- **T-03:** Verificar `1,096` fechas únicas (`01/01/2024` al `31/12/2026`) en `dbo.DIM_TIEMPO`.
- **T-04:** Validar el filtro de campaña `2025` en las tres páginas analíticas de Power BI (`S/ 40.20 M` ingresos, `5.10%` merma, `8.04 M kg` a `S/ 5.00/kg`).

---

## 📊 Resultados Consolidados y Experimentos

### Indicadores Financieros y Operativos Validados (100% Cuadrados en Power BI y Databricks)
- **Ingresos Totales:** `S/ 114,176,808.39` (`S/ 114.18 M`)
- **Costo Logístico Total:** `S/ 6,030,034.31` (`S/ 6.03 M` — Flete `88.04%`, Estiba `11.96%`)
- **Ganancia Neta (después de logística):** `S/ 108,146,774.08` (`S/ 108.15 M` — Margen `94.72%`)
- **Volumen Acopiado vs. Vendido:** `24,277,775.41 kg` acopiados vs. `23,023,951.48 kg` vendidos (`5.16%` merma = `1,253,823.93 kg`)
- **Precio Promedio Ponderado:** `S/ 4.96 / kg`

### Matriz Consolidada de Experimentos (`EXP01` – `EXP08`)

| Escenario | Tecnología / Solución | Escala / Configuración | Latencia / Tiempo | Throughput / Resultado Clave | Evidencia |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **EXP01** | MongoDB Atlas (NoSQL) | `1,048,574` docs desde CSV | `2,797.91 ms` → `119.98 ms` (**-95.7%** con índice) | `7,465 docs/s` (`140.47 s`), 100% íntegro | `EXPERIMENTOS/EXP01` |
| **EXP02** | MongoDB Atlas (NoSQL) | `700,000` vs. `3,000,000` docs | 3M: `8,346.36 ms` → `4,491.56 ms` (**-46.19%** con índice) | `4,713` → `5,729 docs/s`; disco `38.27` → `179.12 MB` | `EXPERIMENTOS/EXP02` |
| **EXP03** | Databricks PySpark + Delta | `7` tablas Delta (`1,066,649` reg.) | ETL batch: `291 s` (`4m 51s`); SQL cuadre: `2.588 s` | `3,665 filas/s`; `0` huérfanos (`assert` OK) | `EXPERIMENTOS/EXP03` |
| **EXP04** | Databricks SQL Serverless | `6` visualizaciones sobre Gold | `~2.59 s` renderizado interactivo | `6/6` gráficos validados (Hass `54.89%`, Fuerte `41.05%`) | `EXPERIMENTOS/EXP04` |
| **EXP05** | Databricks PySpark | `718,016` vs. `1,039,999` jabas | `87.49 s` (`1.46 min`) vs. `258.61 s` (`4.31 min`) | `~8,207` → `~4,021 jabas/s` (< meta `5 min`) | `EXPERIMENTOS/EXP05` |
| **EXP06** | SSIS (`Package.dtsx`) | `700,000` vs. `3,300,000` filas | `16.04 s` prom. vs. `75.93 s` prom. (5 corridas c/u) | `43,648` → `43,462 filas/s` (lineal, `-0.4%`) | `EXPERIMENTOS/EXP06` |
| **EXP07** | SSIS A/B (Base vs. Opt.) | `3,300,000` filas (5 corridas c/u) | `75.93 s (±13.43 s)` vs. `83.22 s (±1.54 s)` | Estabilidad mejorada en **88.5%** (sin picos de `97.7 s`) | `EXPERIMENTOS/EXP07` |
| **EXP08** | Power BI Desktop | `PBI-v1.0` vs. `PBI-v2.0` (4 pág.) | `1,534.4 ms` vs. `1,764.8 ms` prom./visual | Máximo `2,017 ms` (**< 3.0 s** umbral aceptado) | `EXPERIMENTOS/EXP08` |

---

## 💡 Conclusiones Técnicas, Recomendaciones y Ética

### Conclusiones Técnicas
1. **Escalabilidad en Memoria vs. Disco:** Databricks (`PySpark` + `Delta Lake`) procesó `1,039,999` jabas en `4 min 18.61 s` (cumpliendo la meta `< 5 min`), mientras que SSIS mantuvo un caudal lineal de `~43,500 filas/s` hasta `3.3M` filas.
2. **Modelado Dimensional e Indexación:** El esquema estrella `JOSBECORSA_DM` permitió respuestas visuales `< 2.02 s` en Power BI, y en MongoDB los índices compuestos redujeron la latencia de consulta entre `46.19%` y `95.7%`.
3. **Calidad e Integridad ETL:** La combinación de `Sort`, `Data Conversion`, restricciones `CHECK/FK` y aserciones `assert` garantizó `0%` duplicados, `0` registros huérfanos y conciliación financiera exacta.
4. **Cumplimiento Normativo y Seguridad:** El uso de hashing **SHA-256**, pseudonimización por `id_cliente` en MongoDB (`0%` PII expuesto) y triggers DML/DDL protege los datos conforme a la **Ley N.° 29733**.

### Recomendaciones Estratégicas
1. **Migración Progresiva a Cloud Data Lakehouse (Prioridad Media):** Trasladar el entorno `Localhost` hacia **Azure Synapse** o **Databricks Cloud** para disponibilidad 24/7 y elasticidad.
2. **Analítica en Tiempo Real / Streaming (Prioridad Media-Alta):** Incorporar **Apache Kafka** o **Spark Streaming** para monitorear precios y mermas de producto perecible en tiempo real.
3. **Gobernanza Avanzada con RLS y DDM (Prioridad Alta – Inmediata):** Implementar *Row-Level Security* (RLS) en Power BI y *Dynamic Data Masking* (DDM) en SQL Server por ubicación.

---

## 📋 Manifiesto de Evidencias (`E-01` – `E-16`)

| Código | Evidencia | Ubicación en el Repositorio | Responsable |
| :--- | :--- | :--- | :--- |
| **E-01** | Dataset original y ficha de procedencia | `EVIDENCIAS/E01/` y `DATASET/` | Agurto García, Josué Naún |
| **E-02** | Dataset procesado y perfil de calidad | `EVIDENCIAS/E02/` | Agurto García, Josué Naún |
| **E-03** | Datos de prueba / sintéticos y método | `EVIDENCIAS/E03/` | Huangal Flores, Antony Jamir |
| **E-04** | Diseño experimental y configuraciones | `EVIDENCIAS/E04/` | Moreno Manrique, Diego Armando |
| **E-05** | Diagrama de arquitectura y esquema de datos | `EVIDENCIAS/E05/` | Moreno Manrique, Diego Armando |
| **E-06** | Scripts SQL/NoSQL/Spark y notebooks | `SQL_NOSQL_SPARK_NOTEBOOKS/` | Vargas Bendezú, Ángel Matthew |
| **E-07** | Resultados de la solución BI | `EVIDENCIAS/E07/` | Moreno Manrique, Diego Armando |
| **E-08** | Resultados de la solución Big Data | `EVIDENCIAS/E08/` | Huangal Flores, Antony Jamir |
| **E-09** | Comparación de escenarios y métricas | `EVIDENCIAS/E09/` | Agurto García, Josué Naún |
| **E-10** | Logs, capturas y visualizaciones | `EVIDENCIAS/E10/` | Vargas Bendezú, Ángel Matthew |
| **E-11** | Conclusiones, recomendaciones y decisiones | `README.md` | Agurto García, Josué Naún |
| **E-12** | Retroalimentación y mejoras implementadas | `EVIDENCIAS/E12/` | Agurto García, Josué Naún |
| **E-13** | Solución BI funcional / demostración | `EVIDENCIAS/E13/` y `POWER_BI/` | Moreno Manrique, Diego Armando |
| **E-14** | Solución Big Data funcional / demostración | `EVIDENCIAS/E14/` | Huangal Flores, Antony Jamir |
| **E-15** | Aportes individuales y defensa | `CONTRIBUCIONES INDIVIDUALES/` | Moreno Manrique, Diego Armando |
| **E-16** | Declaración de uso responsable de IA | Informe Word — Anexo I | Huangal Flores, Antony Jamir |

---

## 📁 Estructura del Repositorio

```text
josbecorsa-bi-bigdata/
├── .gitattributes                                                # Configuración Git LFS para archivos *.xlsx
├── README.md                                                     # Documentación técnica, métricas y guía de replicación
├── COMPONENTES/
│   ├── C01/                                                      # C-01.jpeg (Hardware base de pruebas)
│   ├── C02/                                                      # C-02.jpeg (Sistema operativo)
│   └── C03/                                                      # C-03.png (Motor SQL Server / SSMS)
├── CONTRIBUCIONES INDIVIDUALES/
│   └── CONTRIBUCIONES_INDIVIDUALES_EVIDENCIA_PDF.pdf             # Evidencia consolidada de aportes individuales (E-15)
├── DATASET/
│   └── JOSBECORSA_Palta_2024_2026.xlsx                           # Dataset operativo crudo (11 hojas, 3.32M registros, Git LFS)
├── EVIDENCIAS/
│   ├── E01/                                                      # Dataset original en LFS
│   ├── E02/                                                      # E02 EVIDENCIA.jpeg
│   ├── E03/                                                      # EVIDENCIA_03.pdf
│   ├── E04/                                                      # EVIDENCIA_04 ( Diseño experimental y configuraciones ).pdf
│   ├── E05/                                                      # Arquitectura integrada y esquema Power BI (.png)
│   ├── E07/                                                      # Evidencias solución BI (Parte 1, 2 y 3)
│   ├── E08/                                                      # Dashboard y métricas de rendimiento PySpark Databricks
│   ├── E09/                                                      # EVIDENCIA_09 (Comparación de escenarios y métricas).pdf
│   ├── E10/                                                      # EVIDENCIA_10 ( Logs, capturas y visualizaciones ).pdf
│   ├── E12/                                                      # EVIDENCIA_12 ( Retroalimentación y mejoras implementadas ).pdf
│   ├── E13/                                                      # Capturas y archivo JOSBECORSA_Dashboard Final.pbix
│   └── E14/                                                      # Capturas Databricks y notebook etl1M.ipynb
├── EXPERIMENTOS/
│   ├── EXP01/                                                    # Carga masiva CSV e índice compuesto en MongoDB
│   ├── EXP02/                                                    # Escalamiento 700K vs 3M docs + experimento2_volumen_mongodb.py
│   ├── EXP03/                                                    # ETL PySpark en Databricks y validación financiera 1M
│   ├── EXP04/                                                    # Dashboard Databricks y EXP04_notebook_databricks_ingesta_delta.ipynb.ipynb
│   ├── EXP05/                                                    # Comparación de tiempos ETL 700K vs 1M en Databricks
│   ├── EXP06/                                                    # Escalamiento SSIS 700K vs 3.3M filas (5 ejecuciones c/u)
│   ├── EXP07/                                                    # Comparación ETL Principal vs Optimizado en SSIS (3.3M filas)
│   └── EXP08/                                                    # Comparación de rendimiento visual Power BI (v1 vs v2)
├── IMPLEMENTACION SOLUCION BIG DATA/
│   ├── 1/                                                        # 01 - Ingesta de datos (Unity Catalog y spark.read)
│   ├── 2/                                                        # 02 - Almacenamiento (Delta Lake - 7 tablas)
│   ├── 3/                                                        # 03 - Procesamiento y transformación (SSIS + saveAsTable)
│   ├── 4/                                                        # 04 - Particionamiento y distribución (700K y 1M)
│   ├── 5/                                                        # 05 - Consultas y análisis (%sql en Databricks)
│   ├── 6/                                                        # 06 - Orquestación (Notebook ETL secuencial)
│   ├── 7/                                                        # 07 - Monitoreo del rendimiento (time.perf_counter y assert)
│   └── 8/                                                        # 08 - Visualizaciones y dashboard (6 gráficos integrados)
├── OBJETIVOS/
│   ├── OE01/                                                     # Evidencias de rendimiento Power BI (< 3 s)
│   ├── OE02/                                                     # Evidencias de carga 700K y 1M en Databricks
│   ├── OE03/                                                     # Evidencias de integridad (0 ventas sin cliente/lote)
│   └── OE04/                                                     # Evidencias de privacidad en MongoDB (Ley N.° 29733)
├── POWER_BI/
│   └── JOSBECORSA_Dashboard Final.pbix                           # Dashboard gerencial final de 4 páginas en Power BI
├── SQL_NOSQL_SPARK_NOTEBOOKS/
│   ├── 01_schema_oltp.sql                                        # DDL: Base transaccional JOSBECORSA_OLTP
│   ├── 02_automation_objects.sql                                 # Vistas, funciones y SP usp_RegistrarVentaKilo
│   ├── 03_triggers_transactions.sql                              # Triggers DML/DDL, auditoría y transacciones ACID
│   ├── 04_schema_dm.sql                                          # DDL: Data Mart JOSBECORSA_DM (Esquema Estrella)
│   ├── 05_etl_staging_dm.sql                                     # T-SQL: Carga incremental y usp_Poblar_Dim_Tiempo
│   ├── EXP02_nosql_mongodb_escalabilidad_700k_3m.py.py           # Script Python de escalamiento en MongoDB Atlas
│   ├── EXP03_notebook_databricks_etl_700k_excel.ipynb            # Notebook Databricks ETL (700K)
│   ├── EXP03_notebook_databricks_etl_1m_excel.ipynb              # Notebook Databricks ETL (1M)
│   └── EXP04_notebook_databricks_ingesta_delta.ipynb.ipynb       # Notebook Databricks Delta Lake y SQL
├── SSIS ETL/
│   └── PROCESO ETL JOSBECORSA.zip                                # Proyecto SSIS comprimido (Package.dtsx y solución)
└── TESTS/
    ├── T01/                                                      # T01_EVIDENCIA.jpeg (Bloqueo de precio > 30% ROLLBACK)
    ├── T02/                                                      # T02_EVIDENCIA.jpeg (Desduplicación Sort en SSIS)
    ├── T03/                                                      # T-03.png (Calendario DIM_TIEMPO 1,096 fechas)
    └── T04/                                                      # T-04 (1..3).png (Validación filtro Campaña 2025 en Power BI)
```
