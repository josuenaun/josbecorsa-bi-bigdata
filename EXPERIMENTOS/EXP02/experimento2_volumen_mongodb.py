import time
import pandas as pd
from pymongo import MongoClient, ASCENDING
from pymongo.errors import PyMongoError

# 1. Conexión a MongoDB Atlas
URI = "mongodb+srv://matthewvargas789_db_user:OUflLse2ZiKvszqk@cluster0.1no4m3q.mongodb.net/?retryWrites=true&w=majority"
client = MongoClient(URI)
db = client["josbecorsa_nosql"]

# Limpiar colecciones previas para tener los 512 MB libres del plan gratuito
if "sample_mflix" in client.list_database_names():
    client.drop_database("sample_mflix")
for col_existente in db.list_collection_names():
    if col_existente.startswith("ventas_exp"):
        db.drop_collection(col_existente)

# 2. Lectura automática de FACT_VENTAS.csv
archivo = "FACT_VENTAS.csv"
with open(archivo, "r", encoding="utf-8-sig") as f:
    primera_linea = f.readline().strip()

separador = ";" if ";" in primera_linea else ","
primer_campo = primera_linea.split(separador)[0].strip()
tiene_header = not primer_campo.replace(".", "").isdigit()

columnas_estandar = [
    "id_hecho_venta", "id_tiempo", "id_ubicacion", "id_palta",
    "id_lote", "id_cliente", "kilos_vendidos", "monto_subtotal",
    "monto_descuento", "monto_total"
]

if tiene_header:
    df = pd.read_csv(archivo, sep=separador, encoding="utf-8-sig")
    df.columns = [str(c).strip().lower() for c in df.columns]
else:
    df = pd.read_csv(archivo, sep=separador, header=None, encoding="utf-8-sig")
    df.columns = columnas_estandar[:len(df.columns)]

cols_enteras = ["id_tiempo", "id_ubicacion", "id_palta"]
cols_decimales = ["kilos_vendidos", "monto_total"]
df = df[cols_enteras + cols_decimales].copy()

for c in cols_enteras:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).astype(int)
for c in cols_decimales:
    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", "."), errors="coerce").fillna(0.0).round(2)

base_registros = df.to_dict(orient="records")
n_base = len(base_registros)
print(f"Dataset base: {archivo} ({n_base:,} registros)\n")

pipeline = [
    {"$match": {"id_ubicacion": {"$in": [1, 2, 3]}}},
    {"$group": {
        "_id": "$id_ubicacion",
        "transacciones": {"$sum": 1},
        "total_kilos": {"$sum": "$kilos_vendidos"},
        "total_ingresos": {"$sum": "$monto_total"}
    }},
    {"$sort": {"total_ingresos": -1}}
]

def crear_indice_seguro(col):
    for intento in range(3):
        try:
            col.create_index([("id_ubicacion", ASCENDING)], name="idx_ubicacion")
            return
        except PyMongoError:
            time.sleep(5)
            if "idx_ubicacion" in col.index_information():
                return

volumenes = [700_000, 3_000_000]
resumen = []

for idx_vol, vol in enumerate(volumenes):
    nombre_col = f"ventas_exp2_{vol}"
    col = db[nombre_col]
    col.drop()

    print(f">>> Escenario {idx_vol + 1}: Cargando {vol:,} documentos en '{nombre_col}'...")
    batch_size = 50_000
    t0 = time.perf_counter()

    for inicio in range(0, vol, batch_size):
        fin = min(inicio + batch_size, vol)
        lote = []
        for k in range(inicio, fin):
            doc = base_registros[k % n_base].copy()
            doc["_id"] = k + 1
            lote.append(doc)
        col.insert_many(lote, ordered=False)
        if fin % 500_000 == 0 or fin == vol:
            print(f"    Progreso: {fin:,} / {vol:,} documentos insertados...")

    t_import = time.perf_counter() - t0
    vel_import = vol / t_import

    # Consulta SIN índice (promedio de 3 ejecuciones)
    t_sin_list = []
    for _ in range(3):
        tq = time.perf_counter()
        _ = list(col.aggregate(pipeline))
        t_sin_list.append((time.perf_counter() - tq) * 1000)
    ms_sin = sum(t_sin_list) / len(t_sin_list)

    # Crear índice sobre id_ubicacion (ligero para M0)
    t_idx0 = time.perf_counter()
    crear_indice_seguro(col)
    ms_idx = (time.perf_counter() - t_idx0) * 1000

    # Consulta CON índice (promedio de 3 ejecuciones)
    t_con_list = []
    for _ in range(3):
        tq = time.perf_counter()
        _ = list(col.aggregate(pipeline))
        t_con_list.append((time.perf_counter() - tq) * 1000)
    ms_con = sum(t_con_list) / len(t_con_list)

    # Medir espacio real utilizado (MB) mediante collStats en Atlas
    stats = db.command("collStats", nombre_col)
    mb_datos_bson = stats["size"] / (1024 ** 2)
    mb_disco_wt = stats["storageSize"] / (1024 ** 2)
    mb_indices = stats["totalIndexSize"] / (1024 ** 2)
    mb_total = mb_disco_wt + mb_indices

    resumen.append({
        "vol": vol,
        "t_import": t_import,
        "vel_import": vel_import,
        "mb_datos": mb_datos_bson,
        "mb_disco": mb_disco_wt,
        "mb_idx": mb_indices,
        "mb_total": mb_total,
        "ms_sin": ms_sin,
        "ms_idx": ms_idx,
        "ms_con": ms_con
    })

    if idx_vol < len(volumenes) - 1:
        col.drop()

print("\n==========================================================================================")
print("EXPERIMENTO 2 (EXP02 - ÁNGEL VARGAS): AUMENTO DE VOLUMEN EN MONGODB ATLAS (700K VS. 3M)")
print("==========================================================================================")
print(f"{'Volumen (docs)':<15} | {'Import (s)':<10} | {'Docs/s':<9} | {'Disco+Idx (MB)':<14} | {'Sin Idx (ms)':<12} | {'Con Idx (ms)':<12}")
print("-" * 86)
for r in resumen:
    print(f"{r['vol']:<15,} | {r['t_import']:<10.2f} | {r['vel_import']:<9,.0f} | {r['mb_total']:<14.2f} | {r['ms_sin']:<12.2f} | {r['ms_con']:<12.2f}")

f_vol = resumen[1]["vol"] / resumen[0]["vol"]
f_imp = resumen[1]["t_import"] / resumen[0]["t_import"]
f_esp = resumen[1]["mb_total"] / resumen[0]["mb_total"]
f_sin = resumen[1]["ms_sin"] / resumen[0]["ms_sin"]
f_con = resumen[1]["ms_con"] / resumen[0]["ms_con"]

print("\n--- FACTORES DE CRECIMIENTO (DE 700,000 A 3,000,000 DOCUMENTOS) ---")
print(f"Factor de volumen           : {f_vol:.2f}x")
print(f"Crecimiento tiempo carga    : {f_imp:.2f}x ({resumen[0]['t_import']:.2f} s -> {resumen[1]['t_import']:.2f} s)")
print(f"Crecimiento espacio total   : {f_esp:.2f}x ({resumen[0]['mb_total']:.2f} MB -> {resumen[1]['mb_total']:.2f} MB)")
print(f"Crecimiento consulta SIN idx: {f_sin:.2f}x ({resumen[0]['ms_sin']:.2f} ms -> {resumen[1]['ms_sin']:.2f} ms)")
print(f"Crecimiento consulta CON idx: {f_con:.2f}x ({resumen[0]['ms_con']:.2f} ms -> {resumen[1]['ms_con']:.2f} ms)")