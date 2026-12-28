import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf8")
E = Path(__file__).resolve().parent
CRUDOS = E / "datos" / "crudos"
PROC = E / "datos" / "procesados"
SEED = 20261020
ITER = 2000
# Referencia de los crudos en el repositorio SIS233; no identifica el ejecutable de noviembre.
COMMIT = "ebecebc7c9672d01c7ffecac76c0325aaad95f13"


def verify_inputs():
    hashes = (E / 'B3_hashes_crudos.txt').read_text(encoding='utf8').splitlines()
    expected = {name: sha for sha, name in (line.split('  ', 1) for line in hashes)}
    actual = {p.relative_to(E).as_posix() for p in CRUDOS.rglob('*') if p.is_file()}
    if len(hashes) != 9 or actual != expected.keys():
        raise ValueError('Se requieren los nueve crudos declarados en B3')
    for name, sha in expected.items():
        with (E / name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != sha:
                raise ValueError(f'Crudo distinto de B3: {name}')


def check_blocks(rows, info, order, config):
    """Contrastar orden, contenido y unidades de replicación antes de inferir."""
    expected = []
    for block in range(1, config['bloques'] + 1):
        scenarios = list(config['escenarios'])
        random.Random(config['semilla'] + 1000 + block).shuffle(scenarios)
        expected.append({'block': block, 'orden': '>'.join(scenarios)})
    if order != expected or config['semilla'] != SEED:
        raise ValueError('Orden incompatible con el diseño de bloques')
    runs = [(o['block'], s, p) for o in order for s in o['orden'].split('>')
            for p in (config['politicas_e3'] if s == 'E3' else ['fixed'])]
    size = config['mensajes_por_bloque']
    if len(rows) != size * len(runs) or len(rows) != config['mensajes_totales']:
        raise ValueError('Recuento de registros incompatible con config.json')
    def key(row):
        return row['block'], row['scenario'], row['policy']
    reference = {}
    for i, (run, meta) in enumerate(zip(runs, info, strict=True)):
        group = rows[i * size:(i + 1) * size]
        if (key(meta) != run or meta['messages'] != size or
                meta['delivered'] != sum(r['delivered'] for r in group) or
                any(key(r) != run or r['cpu_ms'] != meta['cpu_ms_per_message'] for r in group)):
            raise ValueError(f'Corrida incompatible con blocks.jsonl: {run}')
        inputs = {r['message_id']: (r['topic'], r['topic_category'], r['declared_type'],
                                     r['content_asset'], r['app_bytes']) for r in group}
        if len(inputs) != size or inputs != reference.setdefault(run[0], inputs):
            raise ValueError(f'Mensajes duplicados o sin pareja: {run}')
        if any(r['overhead_bytes'] != r['wire_bytes'] - r['app_bytes'] for r in group):
            raise ValueError(f'Sobrecarga incoherente: {run}')


def load_jsonl(p):
    with p.open(encoding="utf8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def write_csv(p, fields, rows):
    with p.open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("" if r.get(k) is None else r.get(k)) for k in fields})


def mean_ci(vals, seed=SEED, iters=ITER):
    a = np.asarray(vals, dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(iters, len(a)))
    lo, hi = np.percentile(a[idx].mean(axis=1), [2.5, 97.5])
    return round(float(a.mean()), 6), round(float(lo), 6), round(float(hi), 6)


def dz_paired(a, b):
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    sd = float(d.std(ddof=1))
    mean = float(d.mean())
    if sd < max(1e-6, 0.01 * abs(mean)):
        return ""
    return round(mean / sd, 6)


def holm(pairs):
    ordered = sorted(pairs, key=lambda x: x[1])
    m = len(ordered)
    out = {}
    prev = 0.0
    for i, (key, p) in enumerate(ordered):
        val = min(1.0, (m - i) * p)
        prev = max(prev, val)
        out[key] = round(prev, 8)
    return out


def wilson(k, n):
    if n == 0:
        return 0.0, 0.0
    z = 1.959963984540054
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return round(max(0.0, c - h), 6), round(min(1.0, c + h), 6)


def tidy_rows(rows):
    out = []
    for r in rows:
        t = dict(r)
        t["desajuste_topico_tipo"] = r["topic_category"] != r["declared_type"]
        t["desajuste_activo_declarado"] = r["content_asset"] != r["declared_type"]
        t["anomalia_latencia"] = not (0 <= r["latency_ms"] < 500)
        t["anomalia_wire"] = (r["wire_bytes"] < r["app_bytes"]) or (r["overhead_bytes"] < 0)
        t["anomalia_exposicion"] = not (0 <= r["eavesdropper_exposure"] <= 1 and 0 <= r["broker_exposure"] <= 1)
        t["faltante_rss_kb"] = r["rss_kb"] is None
        t["faltante_decrypt_ok"] = r["decrypt_ok"] is None
        t["faltante_tls"] = r["tls_version"] is None
        t["registro_valido"] = not (t["anomalia_latencia"] or t["anomalia_wire"] or t["anomalia_exposicion"])
        t["incluido_analisis_principal"] = t["registro_valido"]
        t["motivo_exclusion"] = ""
        out.append(t)
    return out


def block_means(rows, key, group_field="scenario"):
    d = {}
    for r in rows:
        d.setdefault((r["block"], r[group_field]), []).append(r[key])
    return {k: sum(v) / len(v) for k, v in d.items()}


def summarize(rows, tag, group_field="scenario"):
    blocks = sorted({r["block"] for r in rows})
    groups = sorted({r[group_field] for r in rows})
    metrics = ["latency_ms", "overhead_bytes", "cpu_ms", "eavesdropper_exposure", "broker_exposure"]
    bm = {m: block_means(rows, m, group_field) for m in metrics}
    out = []
    for s in groups:
        sub = [r for r in rows if r[group_field] == s]
        item = {"grupo": tag, "escenario_o_politica": s, "registros": len(sub), "bloques": len(blocks)}
        for m in metrics:
            vals = [bm[m][(b, s)] for b in blocks]
            est, lo, hi = mean_ci(vals, seed=SEED + len(s) + len(m))
            item[m + "_media"] = est
            item[m + "_ic95_inf"] = lo
            item[m + "_ic95_sup"] = hi
        item["entregados_pct"] = round(100 * sum(bool(r["delivered"]) for r in sub) / item["registros"], 4)
        item["protegidos_pct"] = round(100 * sum(r["protection"] != "none" for r in sub) / item["registros"], 4)
        item["tls_pct"] = round(100 * sum(r["channel"] == "tls" for r in sub) / item["registros"], 4)
        item["carga_cifrada_pct"] = round(100 * sum(bool(r["encrypted_payload"]) for r in sub) / item["registros"], 4)
        out.append(item)
    return out, bm, blocks, groups


def friedman_for(bm, blocks, groups, metric):
    samples = [[bm[metric][(b, g)] for b in blocks] for g in groups]
    chi2, p = stats.friedmanchisquare(*samples)
    w = float(chi2) / (len(blocks) * (len(groups) - 1))
    return round(float(chi2), 6), float(f"{p:.6g}"), round(w, 6)


def main():
    verify_inputs()
    PROC.mkdir(parents=True, exist_ok=True)
    main_rows = tidy_rows(load_jsonl(CRUDOS / "main" / "all.jsonl"))
    sens_rows = tidy_rows(load_jsonl(CRUDOS / "sensitivity" / "all.jsonl"))
    tamper = load_jsonl(CRUDOS / "tamper_raw.jsonl")
    blocks_raw = load_jsonl(CRUDOS / "main" / "blocks.jsonl")
    config = json.loads((CRUDOS / "main" / "config.json").read_text(encoding="utf8"))
    orden = load_jsonl(CRUDOS / 'main/order.jsonl')
    check_blocks(main_rows, blocks_raw, orden, config)
    check_blocks(sens_rows, load_jsonl(CRUDOS / 'sensitivity/blocks.jsonl'),
                 load_jsonl(CRUDOS / 'sensitivity/order.jsonl'),
                 json.loads((CRUDOS / 'sensitivity/config.json').read_text(encoding='utf8')))
    counts = Counter(r['scenario'] for r in tamper)
    if counts != {s: 30 for s in config['escenarios']} or any(type(r['detected']) is not bool for r in tamper):
        raise ValueError('Ensayos de alteración incompletos o mal codificados')
    if any(not r['registro_valido'] for rows in (main_rows, sens_rows) for r in rows):
        raise ValueError('Anomalía crítica: revisar antes de analizar los bloques')

    tidy_fields = list(main_rows[0].keys())
    write_csv(PROC / "tidy_mensajes.csv", tidy_fields, main_rows)
    write_csv(E / "B5_datos_procesados.csv", tidy_fields, main_rows)
    write_csv(PROC / "tidy_sensibilidad.csv", list(sens_rows[0].keys()), sens_rows)
    write_csv(PROC / "tamper_tidy.csv", list(tamper[0].keys()), tamper)
    flat_blocks = []
    for b in blocks_raw:
        row = {k: (json.dumps(v, ensure_ascii=False, sort_keys=True) if isinstance(v, (dict, list)) else v) for k, v in b.items()}
        flat_blocks.append(row)
    write_csv(PROC / "bloques_brutos.csv", list(flat_blocks[0].keys()), flat_blocks)

    n = len(main_rows)
    clean = [r for r in main_rows if not r['desajuste_topico_tipo']]
    missing_rss = sum(r['faltante_rss_kb'] for r in main_rows)
    rss_note = f'rss_kb instrumentado; {missing_rss}/{n} nulos en Windows; sin imputación'
    bitacora = [
        {"paso": 1, "accion": "lectura de crudos", "registros_entrada": n + len(sens_rows) + len(tamper), "registros_salida": n + len(sens_rows) + len(tamper), "criterio": "SHA-256 verificado contra B3_hashes_crudos.txt", "justificacion_antes_de_resultados": "No se modifica ningún archivo de datos/crudos/; solo lectura", "archivo_salida": "B3_hashes_crudos.txt"},
        {"paso": 2, "accion": "normalización tidy", "registros_entrada": n, "registros_salida": n, "criterio": "Una fila por mensaje; cada columna una variable; tipos booleanos y numéricos explícitos", "justificacion_antes_de_resultados": "Wickham (2014), Tidy data, DOI 10.18637/jss.v059.i10", "archivo_salida": "datos/procesados/tidy_mensajes.csv"},
        {"paso": 3, "accion": "detección y marcado de anomalías", "registros_entrada": n, "registros_salida": n, "criterio": "latencia fuera [0,500) ms, wire_bytes < app_bytes, overhead_bytes < 0, exposición fuera [0,1]", "justificacion_antes_de_resultados": "Se marcan sin borrar; no se decide exclusión alguna observando resultados", "archivo_salida": "datos/procesados/tidy_mensajes.csv"},
        {"paso": 4, "accion": "registro de campos faltantes", "registros_entrada": n, "registros_salida": n, "criterio": rss_note, "justificacion_antes_de_resultados": "Distinguir el fallo de medición de memoria de los nulos por inaplicabilidad de descifrado o TLS", "archivo_salida": "B2_validez_confiabilidad.md"},
        {"paso": 5, "accion": "inclusión principal", "registros_entrada": n, "registros_salida": n, "criterio": f"Conservar los {n-len(clean)} desajustes tópico/tipo inducidos", "justificacion_antes_de_resultados": "El generador los introduce para comparar reglas de selección. Son mensajes procesados; la admisión estricta de la pasarela física no se evaluó aquí", "archivo_salida": "B5_datos_procesados.csv"},
        {"paso": 6, "accion": "decisión de depuración alternativa (sensibilidad)", "registros_entrada": n, "registros_salida": len(clean), "criterio": "Excluir filas con desajuste_topico_tipo=true", "justificacion_antes_de_resultados": "Evaluar la dependencia de la conclusión respecto de metadatos discordantes sin alterar el apareamiento", "archivo_salida": "B5_sensibilidad.csv"},
        {"paso": 7, "accion": "agregación por bloque y bootstrap", "registros_entrada": n, "registros_salida": len(blocks_raw), "criterio": f"Media por bloque; IC95 percentil con {ITER} remuestreos y semilla base {SEED}", "justificacion_antes_de_resultados": "Respeta el apareamiento por bloque y evita seudorreplicación", "archivo_salida": "B5_resultados.csv"},
        {"paso": 8, "accion": "sensibilidad de políticas", "registros_entrada": len(sens_rows), "registros_salida": 30 * 4, "criterio": "P1, P2, P3, P4 sobre datos/crudos/sensitivity/ con la misma semilla", "justificacion_antes_de_resultados": "Contrasta la regla selectiva frente a alternativas uniformes o compuestas", "archivo_salida": "B5_sensibilidad.csv"},
    ]
    write_csv(E / "B5_bitacora.csv", ["paso", "accion", "registros_entrada", "registros_salida", "criterio", "justificacion_antes_de_resultados", "archivo_salida"], bitacora)

    summary, bm, blocks, scenarios = summarize(main_rows, "principal")
    base = {s: next(x for x in summary if x["escenario_o_politica"] == s) for s in scenarios}
    results = []
    for s in scenarios:
        x = base[s]
        red = round(100 * (1 - x["eavesdropper_exposure_media"] / base["E0"]["eavesdropper_exposure_media"]), 4) if s != "E0" else 0.0
        results.append({
            "metrica": "resumen_escenario", "escenario_o_politica": s,
            "estimacion": x["latency_ms_media"], "unidad": "ms",
            "ic95_inf": x["latency_ms_ic95_inf"], "ic95_sup": x["latency_ms_ic95_sup"],
            "tamano_efecto": dz_paired([bm["latency_ms"][(b, s)] for b in blocks], [bm["latency_ms"][(b, "E0")] for b in blocks]) if s != "E0" else 0.0,
            "referencia": "E0", "prueba": "bootstrap_bloques", "estadistico": "", "p": "",
            "kendall_w": "", "p_holm": "", "n_bloques": len(blocks),
            "nota": f"sobrecarga={x['overhead_bytes_media']} B; cpu={x['cpu_ms_media']} ms; exposicion={x['eavesdropper_exposure_media']}; reduccion_exposicion_vs_E0={red} %; entrega={x['entregados_pct']} %",
        })
        dz_exp = dz_paired([bm["eavesdropper_exposure"][(b, s)] for b in blocks], [bm["eavesdropper_exposure"][(b, "E0")] for b in blocks]) if s != "E0" else 0.0
        results.append({
            "metrica": "exposicion_observador", "escenario_o_politica": s,
            "estimacion": x["eavesdropper_exposure_media"], "unidad": "indice_0_1",
            "ic95_inf": x["eavesdropper_exposure_ic95_inf"], "ic95_sup": x["eavesdropper_exposure_ic95_sup"],
            "tamano_efecto": dz_exp,
            "referencia": "E0", "prueba": "bootstrap_bloques", "estadistico": "", "p": "",
            "kendall_w": "", "p_holm": "", "n_bloques": len(blocks),
            "nota": f"reduccion_vs_E0={red} %; exposicion_broker={x['broker_exposure_media']}" + ("; dz omitido por dispersión mínima de las diferencias; ver W global" if dz_exp == "" else ""),
        })
        results.append({
            "metrica": "cpu_por_mensaje", "escenario_o_politica": s,
            "estimacion": x["cpu_ms_media"], "unidad": "ms",
            "ic95_inf": x["cpu_ms_ic95_inf"], "ic95_sup": x["cpu_ms_ic95_sup"],
            "tamano_efecto": dz_paired([bm["cpu_ms"][(b, s)] for b in blocks], [bm["cpu_ms"][(b, "E0")] for b in blocks]) if s != "E0" else 0.0,
            "referencia": "E0", "prueba": "bootstrap_bloques", "estadistico": "", "p": "",
            "kendall_w": "", "p_holm": "", "n_bloques": len(blocks),
            "nota": rss_note,
        })
    for metric, label in [("latency_ms", "latencia_ms"), ("cpu_ms", "cpu_ms"), ("eavesdropper_exposure", "exposicion")]:
        chi2, p, w = friedman_for(bm, blocks, scenarios, metric)
        results.append({"metrica": label, "escenario_o_politica": "E0;E1;E2;E3", "estimacion": "", "unidad": "", "ic95_inf": "", "ic95_sup": "", "tamano_efecto": round(w, 6), "referencia": "entre_escenarios", "prueba": "Friedman", "estadistico": chi2, "p": p, "kendall_w": w, "p_holm": "", "n_bloques": len(blocks), "nota": "Kendall W reportado como tamaño del efecto; IC95 por escenario arriba"})
    tests = {}
    differences = {}
    for s in ["E0", "E1", "E2"]:
        differences[s] = np.array([bm['latency_ms'][b, 'E3'] - bm['latency_ms'][b, s] for b in blocks])
        tests[s] = stats.wilcoxon(differences[s], alternative='two-sided')
    ph = holm([(s, float(test.pvalue)) for s, test in tests.items()])
    for s, test in tests.items():
        d = differences[s]
        estimate, lo, hi = mean_ci(d)
        results.append({"metrica": "posthoc_latencia", "escenario_o_politica": f"E3 vs {s}",
                        "estimacion": estimate, "unidad": "ms", "ic95_inf": lo, "ic95_sup": hi,
                        "tamano_efecto": dz_paired(d, 0), "referencia": s, "prueba": "Wilcoxon",
                        "estadistico": float(test.statistic), "p": round(float(test.pvalue), 10),
                        "kendall_w": "", "p_holm": ph[s], "n_bloques": len(blocks),
                        "nota": "Exploratorio: media y bootstrap de diferencias E3 menos referencia; p bilateral de rangos con signo"})
    for s in scenarios:
        group = [r for r in tamper if r["scenario"] == s]
        k = sum(bool(r["detected"]) for r in group)
        lo, hi = wilson(k, len(group))
        results.append({"metrica": "deteccion_alteracion", "escenario_o_politica": s, "estimacion": round(100 * k / len(group), 4), "unidad": "%", "ic95_inf": round(100 * lo, 4), "ic95_sup": round(100 * hi, 4), "tamano_efecto": "", "referencia": "30 alteraciones inyectadas", "prueba": "Wilson_IC95", "estadistico": f"{k}/{len(group)}", "p": "", "kendall_w": "", "p_holm": "", "n_bloques": "", "nota": "mecanismos: " + str(dict(Counter(r['mechanism'] for r in group)))})
    for r in results:
        if r['referencia'] == r['escenario_o_politica']:
            r['tamano_efecto'] = ''  # El grupo de referencia no se contrasta consigo mismo.
    write_csv(E / "B5_resultados.csv", ["metrica", "escenario_o_politica", "estimacion", "unidad", "ic95_inf", "ic95_sup", "tamano_efecto", "referencia", "prueba", "estadistico", "p", "kendall_w", "p_holm", "n_bloques", "nota"], results)

    sens = []
    s_summary, s_bm, s_blocks, s_scen = summarize(clean, "depuracion_alternativa_sin_desajustes")
    for metric, label in [('eavesdropper_exposure', 'exposicion_observador'), ('latency_ms', 'latencia_ms')]:
        chi2, p, w = friedman_for(s_bm, s_blocks, s_scen, metric)
        original_p = friedman_for(bm, blocks, scenarios, metric)[1]
        def direction(data, ids):
            return np.sign(sum(data[metric][b, 'E3'] - data[metric][b, 'E0'] for b in ids))
        changed = (p < .05) != (original_p < .05) or direction(bm, blocks) != direction(s_bm, s_blocks)
        for x in s_summary:
            sens.append({'analisis': 'depuracion_alternativa', 'decision': 'excluir desajuste_topico_tipo',
                         'metrica': label, 'escenario_o_politica': x['escenario_o_politica'],
                         'estimacion': x[metric + '_media'], 'unidad': 'ms' if metric == 'latency_ms' else 'indice_0_1',
                         'ic95_inf': x[metric + '_ic95_inf'], 'ic95_sup': x[metric + '_ic95_sup'],
                         'estadistico': chi2, 'p': p, 'tamano_efecto': w, 'cambia_conclusion': 'sí' if changed else 'no',
                         'registros': x['registros'], 'nota': 'Friedman y W globales; cambio de decisión al 5 % o del signo E3−E0'})

    p_summary, p_bm, p_blocks, policies = summarize(sens_rows, "politicas_E3_sensibilidad", "policy")
    for metric, label in [("eavesdropper_exposure", "exposicion_observador"), ("latency_ms", "latencia_ms")]:
        chi2, p, w = friedman_for(p_bm, p_blocks, policies, metric)
        for x in p_summary:
            sens.append({"analisis": "politicas_E3", "decision": "P1/P2/P3/P4 con semilla 20261020", "metrica": label, "escenario_o_politica": x["escenario_o_politica"], "estimacion": x[metric + "_media"], "unidad": "indice_0_1" if metric == "eavesdropper_exposure" else "ms", "ic95_inf": x[metric + "_ic95_inf"], "ic95_sup": x[metric + "_ic95_sup"], "estadistico": chi2, "p": p, "tamano_efecto": w, "cambia_conclusion": "no", "registros": x["registros"]})
    for x in p_summary:
        sens.append({"analisis": "politicas_E3_detalle", "decision": "P1/P2/P3/P4", "metrica": "sobrecarga_y_cobertura", "escenario_o_politica": x["escenario_o_politica"], "estimacion": x["overhead_bytes_media"], "unidad": "bytes", "ic95_inf": x["overhead_bytes_ic95_inf"], "ic95_sup": x["overhead_bytes_ic95_sup"], "estadistico": "", "p": "", "tamano_efecto": "", "cambia_conclusion": "no", "registros": x["registros"], "nota": f"exposicion_broker={x['broker_exposure_media']}; tls={x['tls_pct']} %; carga_cifrada={x['carga_cifrada_pct']} %"})
    for row in sens:
        if row['analisis'].startswith('politicas_E3'):
            row['cambia_conclusion'] = 'no aplica: contraste entre políticas'
    write_csv(E / "B5_sensibilidad.csv", ["analisis", "decision", "metrica", "escenario_o_politica", "estimacion", "unidad", "ic95_inf", "ic95_sup", "estadistico", "p", "tamano_efecto", "cambia_conclusion", "registros", "nota"], sens)

    complete = sum(1 for o in orden if sorted(o["orden"].split(">")) == ["E0", "E1", "E2", "E3"])
    unique_orders = len({o["orden"] for o in orden})
    shapiro_lat = {s: float(stats.shapiro([bm["latency_ms"][(b, s)] for b in blocks]).pvalue) for s in scenarios}
    shapiro_cpu = {s: float(stats.shapiro([bm["cpu_ms"][(b, s)] for b in blocks]).pvalue) for s in scenarios}
    min_lat = min(shapiro_lat, key=shapiro_lat.get)
    min_cpu = min(shapiro_cpu, key=shapiro_cpu.get)
    supuestos = [
        {"supuesto": "Apareamiento y bloques completos", "prueba_asociada": "Friedman / Wilcoxon", "comprobacion": "Cada bloque contiene los cuatro escenarios exactamente una vez", "resultado": "cumplido" if complete == len(blocks) == 30 else "revisar", "valor": f"{complete}/{len(orden)} bloques; {len(blocks)} bloques analizados", "interpretacion": "La unidad de replicación es el bloque, no el mensaje; evita seudo-replicación", "archivo_origen": "datos/crudos/main/order.jsonl; B5_resultados.csv"},
        {"supuesto": "Independencia entre bloques y orden aleatorizado", "prueba_asociada": "Friedman / bootstrap de bloques", "comprobacion": "Se reconstruyó el orden y se cotejaron identificadores y recuentos con all y blocks", "resultado": "orden verificado; independencia asumida", "valor": f"semilla={config['semilla']}; {unique_orders} secuencias distintas en {len(orden)} bloques", "interpretacion": "La aleatorización dentro del bloque no descarta dependencia temporal entre bloques; P1–P4 siguen orden fijo", "archivo_origen": "datos/crudos/main/order.jsonl; datos/crudos/main/config.json; datos/crudos/sensitivity/blocks.jsonl"},
        {"supuesto": "Respuestas continuas apareadas y 30 repeticiones", "prueba_asociada": "Friedman", "comprobacion": "Medias por bloque de latencia, CPU y exposición; 30 diferencias apareadas", "resultado": "cumplido", "valor": f"{len(blocks)} bloques x {len(scenarios)} escenarios = {len(blocks) * len(scenarios)} medias", "interpretacion": "Friedman no exige normalidad ni esfericidad; se reporta Kendall W como tamaño del efecto", "archivo_origen": "B5_datos_procesados.csv; B5_resultados.csv"},
        {"supuesto": "Normalidad (solo informativa)", "prueba_asociada": "Shapiro-Wilk sobre medias de bloque", "comprobacion": "Mínimo p entre escenarios por variable", "resultado": "informativo", "valor": f"latencia p={shapiro_lat[min_lat]:.6g} ({min_lat}); CPU p={shapiro_cpu[min_cpu]:.6g} ({min_cpu})", "interpretacion": "Friedman compara rangos, sin exigir normalidad. Esta comprobación no evalúa independencia ni simetría de las diferencias", "archivo_origen": "B5_datos_procesados.csv"},
        {"supuesto": "Simetría de diferencias de latencia", "prueba_asociada": "Wilcoxon bilateral y ajuste de Holm en tres contrastes", "comprobacion": "Dispersión, asimetría muestral y ceros por par", "resultado": "exploratorio; simetría no garantizada", "valor": "; ".join(f"E3-{s}: DE={d.std(ddof=1):.4f} ms; asimetría={stats.skew(d, bias=False):.3f}; ceros={sum(d==0)}" for s,d in differences.items()), "interpretacion": "Los rangos con signo no prueban equivalencia ni contrastan directamente las medias. Interpretación de localización condicionada a la simetría", "archivo_origen": "B5_datos_procesados.csv; B5_resultados.csv"},
        {"supuesto": "Remuestreo de unidades completas", "prueba_asociada": "Bootstrap de bloques", "comprobacion": "Se remuestrean las medias o las diferencias apareadas de 30 bloques con reemplazo", "resultado": "implementado", "valor": f"{ITER} remuestreos; base={SEED}; IC95 percentiles 2,5–97,5", "interpretacion": "Semilla para medias = base + longitud del código de grupo + longitud del nombre de variable; para diferencias = base. IC puntuales, no simultáneos", "archivo_origen": "B5_preparar_analizar.py; B5_resultados.csv"},
        {"supuesto": "Proporción binomial", "prueba_asociada": "Intervalo de Wilson", "comprobacion": "Respuestas binarias y 30 ensayos por condición", "resultado": "conteos verificados", "valor": "; ".join(r['escenario_o_politica']+' '+r['estadistico'] for r in results if r['prueba']=='Wilson_IC95'), "interpretacion": "IC por condición bajo independencia y probabilidad común de detección; no garantiza detección universal", "archivo_origen": "datos/crudos/tamper_raw.jsonl; B5_resultados.csv"},
        {"supuesto": "Tamaño del efecto interpretable", "prueba_asociada": "dz apareado y W de Kendall", "comprobacion": "dz = media de diferencias / DE muestral. Se omite si DE < max(1e-6; 0,01 × valor absoluto de la media) o si el grupo es su propia referencia", "resultado": "criterio de estabilidad descriptiva", "valor": "; ".join(f"{r['metrica']}: W={r['kendall_w']}" for r in results if r['prueba']=='Friedman'), "interpretacion": "W = χ² / [bloques × (grupos − 1)] cuantifica concordancia global de rangos, no magnitud de una diferencia entre dos grupos. La exposición se informa también como reducción relativa", "archivo_origen": "B5_resultados.csv"},
        {"supuesto": "Integridad y ausencia de imputación", "prueba_asociada": "Control de calidad", "comprobacion": "SHA-256 de nueve crudos y anomalías marcadas sin borrar filas", "resultado": "verificado", "valor": f"anomalías críticas={sum(not r['registro_valido'] for r in main_rows)}; {rss_note}; decrypt_ok nulo={sum(r['faltante_decrypt_ok'] for r in main_rows)}; tls nulo={sum(r['faltante_tls'] for r in main_rows)}; desajustes={n-len(clean)}", "interpretacion": f"La depuración alternativa conserva {len(clean)} registros. Ver decisiones y contrastes en las tablas indicadas", "archivo_origen": "B5_bitacora.csv; B5_sensibilidad.csv"},
    ]
    write_csv(E / "B5_supuestos.csv", ["supuesto", "prueba_asociada", "comprobacion", "resultado", "valor", "interpretacion", "archivo_origen"], supuestos)

    b4 = []
    for b in flat_blocks:
        row = dict(b)
        row["fecha_ejecucion"] = config["fecha"]
        row["commit_id"] = COMMIT
        b4.append(row)
    b4_cols = ["fecha_ejecucion", "commit_id"] + list(flat_blocks[0].keys())
    write_csv(E / "B4_resultados_brutos.csv", b4_cols, b4)

    print("tidy:", len(main_rows), "filas; anomalias criticas:", sum(1 for r in main_rows if not r["registro_valido"]))
    print("desajustes_topico_tipo:", sum(1 for r in main_rows if r["desajuste_topico_tipo"]), "faltantes_rss_kb:", sum(1 for r in main_rows if r["faltante_rss_kb"]))
    print("Friedman exposicion:", friedman_for(bm, blocks, scenarios, "eavesdropper_exposure"))
    print("E3 exposicion:", base["E3"]["eavesdropper_exposure_media"], "vs E0:", base["E0"]["eavesdropper_exposure_media"])
    print("sensibilidad:", len(sens), "filas; B4 resultados brutos:", len(b4), "filas")


if __name__ == "__main__":
    main()
