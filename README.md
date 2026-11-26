# Sistema de Inteligencia de Negocios y Gestión de Datos - JOSBECORSA

**Curso:** Base de Datos Avanzadas y Big Data (ISOF1304)  
**Institución:** Universidad Privada del Norte (UPN)  
**Periodo Lectivo:** 2026-2  
**Empresa:** Comercializadora y Acopiadora de Palta JOSBECORSA (RUC: 20612766135)

---

## 📌 Descripción del Proyecto
Solución integral de arquitectura de datos orientada a resolver la pérdida de trazabilidad en la comercialización de palta por kilogramos, automatizar la liquidación de fletes y estiba, y centralizar indicadores estratégicos. El sistema integra:

- **Capa Transaccional (`JOSBECORSA_OLTP`):** Esquema relacional en SQL Server con catálogos maestros (`Cat_Calidad`, `Cat_VariedadPalta`, `Cat_Ubicacion`, `Cat_Cliente`), operaciones de acopio y logística (`Lote_Acopio`, `Detalle_Jaba`, `Pago_Transportista`, `Pago_Estibador`), ventas por kilogramo (`Venta_Puesto`, `Detalle_Venta_Kilo`, `Venta_Lote`), objetos de automatización, triggers DML/DDL y transacciones ACID.
- **Capa NoSQL (`josbecorsa_nosql`):** Gestión en MongoDB de telemetría e incidencias de cadena de frío (`incidencias_sensores`).
- **Orquestación ETL (`SSIS`):** Solución en SQL Server Integration Services (`PROCESO ETL JOSBECORSA`) para la extracción, limpieza y carga desde el dataset fuente en Excel hacia el entorno SQL Server.
- **Data Warehouse (`JOSBECORSA_DW`):** Modelo estrella de Ralph Kimball compuesto por 5 dimensiones (`DIM_CLIENTE`, `DIM_LOTE`, `DIM_PALTA`, `DIM_TIEMPO`, `DIM_UBICACION`) y 2 tablas de hechos (`FACT_VENTAS` y `FACT_LOGISTICA`).
- **Explotación Analítica (`Power BI`):** Dashboard ejecutivo interactivo (`JOSBECORSA_Dashboard Final.pbix`).

---

## 🛠️ Requisitos Previos y Dependencias
Para desplegar y reproducir la solución se requiere contar con las siguientes herramientas instaladas:

- **Motor de Base de Datos:** Microsoft SQL Server 2022 o superior + SQL Server Management Studio (SSMS).
- **Entorno ETL:** Visual Studio 2022 con la extensión *SQL Server Integration Services Projects*.
- **Explotación Analítica:** Power BI Desktop (Versión 2025/2026).
- **Base de Datos NoSQL:** MongoDB 6.0+ o MongoDB Compass / `mongosh`.
- **Planilla Base:** Microsoft Excel (para la fuente cruda en `data/raw/JOSBECORSA_Palta_2024_2026.xlsx`).

---

## 🚀 Orden de Ejecución y Despliegue

1. **Base de Datos Transaccional (OLTP) en SSMS:**
   - Ejecutar `sql/01_schema_oltp.sql` para crear `JOSBECORSA_OLTP`, sus tablas y catálogos base.
   - Ejecutar `sql/02_automation_objects.sql` (vista `vw_Resumen_Acopio_Jabas`, función `fu_CalcularCostoEstiba` y procedimiento `usp_RegistrarVentaKilo`).
   - Ejecutar `sql/03_triggers_transactions.sql` (tabla `Log_Auditoria_Precios`, triggers `trg_AuditarYControlarPrecioKilo` y `trg_PrevencionDropTable`, y SP transaccional `usp_RegistrarInboundLoteTransaccional`).
   - *(Opcional)* Validar los objetos siguiendo las guías en `prueba_sql/02_prueba.md` y `prueba_sql/03_prueba.md`.
2. **Data Warehouse (DW) en SSMS:**
   - Ejecutar `sql/04_schema_dw (Nueva Version).sql` para crear `JOSBECORSA_DW` con el modelo estrella (`FACT_VENTAS` y `FACT_LOGISTICA`).
3. **Proceso ETL (SSIS y Carga al DW):**
   - Abrir `ssis/PROCESO ETL JOSBECORSA.slnx` en Visual Studio y ejecutar `Package.dtsx` para cargar los datos desde `data/raw/JOSBECORSA_Palta_2024_2026.xlsx`.
   - Ejecutar `sql/05_etl_staging_dw (Nueva Version).sql` (o su tarea equivalente dentro del paquete SSIS) para poblar `DIM_TIEMPO` (2024–2026), dimensiones y tablas de hechos.
4. **Base de Datos NoSQL (MongoDB):**
   - Ejecutar `nosql/01_mongodb_init.js` en `mongosh` (o importar `nosql/incidencias_sensores.json` en MongoDB Compass) para inicializar `josbecorsa_nosql`.
5. **Visualización en Power BI:**
   - Abrir `bi_powerbi/JOSBECORSA_Dashboard Final.pbix` en Power BI Desktop y actualizar la conexión al servidor SQL Server local.

---

## 💡 Decisiones de Negocio, Conclusiones y Recomendaciones

### 🎯 Decisiones Estratégicas de Negocio
1. **Optimización de Rutas de Acopio Provincial-Lima:** A partir de los indicadores de flete y estiba por lote consolidados en `FACT_LOGISTICA` y analizados en Power BI, se renegociaron las tarifas logísticas en las rutas de acopio de provincia.
2. **Control Estricto de Mermas en Cadena de Frío:** La integración de logs no estructurados en MongoDB para el monitoreo de temperatura y humedad durante el traslado permite establecer alertas tempranas ante interrupciones de la cadena de frío.
3. **Protección Comercial por Variación de Precios:** La implementación del trigger de seguridad comercial (`trg_AuditarYControlarPrecioKilo`) bloquea variaciones de precio mayores al 30% y audita los cambios válidos en `Log_Auditoria_Precios`, asegurando consistencia en la facturación a clientes mayoristas.

### 📌 Conclusiones Técnicas y Operativas
- **Trazabilidad Integral de Palta por Kilogramo:** Se consolidó la información del archivo `JOSBECORSA_Palta_2024_2026.xlsx` en una base de datos relacional estandarizada (`JOSBECORSA_OLTP`), integrando el control de ventas por lote (`Venta_Lote`).
- **Modelado Dimensional Orientado al Negocio:** El Data Warehouse diseñado bajo el esquema estrella de Kimball (`JOSBECORSA_DW`) separa los hechos comerciales (`FACT_VENTAS`) y logísticos (`FACT_LOGISTICA`), optimizando las consultas analíticas.
- **Visibilidad Ejecutiva Unificada:** El dashboard desarrollado en Power BI (`JOSBECORSA_Dashboard Final.pbix`) facilita el seguimiento interactivo de volúmenes de acopio, ventas por variedad/calidad, clientes y costos logísticos.

### 💡 Recomendaciones para la Continuidad
- **Automatización de Ejecuciones ETL:** Programar la ejecución automática del paquete `Package.dtsx` mediante SQL Server Agent para asegurar cargas incrementales periódicas sin intervención manual.
- **Expansión de Cobertura NoSQL:** Extender el uso de MongoDB para almacenar encuestas de satisfacción, observaciones de calidad en destino y retroalimentación directa de los compradores en el mercado mayorista.

---

## 📁 Estructura del Repositorio

```text
josbecorsa-bi-bigdata/
├── bi_powerbi/
│   └── JOSBECORSA_Dashboard Final.pbix           # Dashboard ejecutable e interactivo de Power BI
├── data/
│   └── raw/
│       └── JOSBECORSA_Palta_2024_2026.xlsx       # Dataset transaccional fuente en Excel (2024-2026)
├── evidencias/                                   # Repositorio de capturas, informes y pruebas técnicas
│   ├── E02/                                      # Evidencia E02 (.jpeg)
│   ├── E03/                                      # Evidencia E03 (.jpeg)
│   ├── E04/                                      # Evidencia E04 (.jpeg)
│   ├── E05/                                      # Evidencia E05 (.jpeg)
│   ├── E07/                                      # Evidencia E07 (.jpeg)
│   ├── E09/                                      # Informe de Comparación de Escenarios y Métricas E-09 (.pdf)
│   ├── E10/                                      # Evidencia E-10 (.pdf)
│   ├── E12/                                      # Evidencia E12 (.pdf)
│   ├── E15/                                      # Informe de Aportes Individuales y Defensa E-15 (.pdf)
│   └── T01/ ... T04/                             # Evidencias de pruebas T01 a T04 (.jpeg)
├── nosql/
│   ├── 01_mongodb_init.js                        # Script de inicialización de BD e índices en MongoDB
│   └── incidencias_sensores.json                 # Documentos JSON de telemetría e incidencias de frío
├── prueba_sql/
│   ├── 02_prueba.md                              # Guía de pruebas de vista, función y SP de ventas
│   └── 03_prueba.md                              # Guía de pruebas de triggers DML/DDL y SP transaccional
├── sql/
│   ├── 01_schema_oltp.sql                        # DDL: Base de datos transaccional JOSBECORSA_OLTP y catálogos
│   ├── 02_automation_objects.sql                 # DDL: Vista, función escalar y Stored Procedure de ventas
│   ├── 03_triggers_transactions.sql              # DDL: Triggers DML/DDL, auditoría y SP transaccional ACID
│   ├── 04_schema_dw (Nueva Version).sql          # DDL: Data Warehouse JOSBECORSA_DW (FACT_VENTAS y FACT_LOGISTICA)
│   └── 05_etl_staging_dw (Nueva Version).sql     # T-SQL: Carga incremental OLTP -> DW y usp_Poblar_Dim_Tiempo
├── ssis/
│   ├── PROCESO ETL JOSBECORSA.slnx               # Solución de Visual Studio para el proyecto SSIS
│   └── PROCESO ETL JOSBECORSA/
│       ├── Package.dtsx                          # Paquete de flujo de control y datos en Integration Services
│       ├── PROCESO ETL JOSBECORSA.dtproj         # Proyecto SSIS
│       └── Project.params                        # Parámetros del proyecto SSIS
└── README.md                                     # Documentación técnica y guía de despliegue
```
