import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

E = Path(__file__).resolve().parent


def read_csv(p):
    with p.open(encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def f(v):
    return float(v) if v not in ("", None) else None


def source_text():
    return "Fuente: B5_resultados.csv y datos/procesados/tidy_mensajes.csv (crudos: datos/crudos/main/all.jsonl); script: B6_generar_figuras.py"


def fig1(res):
    exp = [r for r in res if r["metrica"] == "exposicion_observador"]
    lat = [r for r in res if r["metrica"] == "resumen_escenario"]
    scen = ["E0", "E1", "E2", "E3"]
    labels = ["E0\nsin protección", "E1\nTLS 1.3", "E2\ncarga AES-GCM", "E3\nhíbrido P3"]
    ex = {r["escenario_o_politica"]: r for r in exp}
    la = {r["escenario_o_politica"]: r for r in lat}
    colors = ["#c44e52", "#4c72b0", "#dd8452", "#55a868"]
    x = range(len(scen))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6))
    fig.suptitle("Comparación principal por escenario: exposición al observador y latencia (30 bloques, semilla 20261020)", fontsize=13, fontweight="bold")

    y = [f(ex[s]["estimacion"]) for s in scen]
    err = [[f(ex[s]["estimacion"]) - f(ex[s]["ic95_inf"]) for s in scen],
           [f(ex[s]["ic95_sup"]) - f(ex[s]["estimacion"]) for s in scen]]
    ax1.bar(x, y, color=colors, width=0.62, label="Media por bloque", yerr=err, capsize=5, ecolor="#222222")
    ax1.set_xticks(list(x), labels)
    ax1.set_ylabel("Índice de exposición (0 = reservado, 1 = expuesto)")
    ax1.set_title("Exposición pasiva al observador (IC 95 % bootstrap)")
    ax1.set_ylim(0, 1.15)
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend(loc="upper right")
    ax1.text(0.5, -0.22, "E3 reduce 82,29 % la exposición frente a E0", transform=ax1.transAxes, ha="center", fontsize=9.5, color="#245b32")

    y2 = [f(la[s]["estimacion"]) for s in scen]
    e2 = [[f(la[s]["estimacion"]) - f(la[s]["ic95_inf"]) for s in scen],
          [f(la[s]["ic95_sup"]) - f(la[s]["estimacion"]) for s in scen]]
    ax2.bar(x, y2, color=colors, width=0.62, label="Media por bloque", yerr=e2, capsize=5, ecolor="#222222")
    ax2.set_xticks(list(x), labels)
    ax2.set_ylabel("Latencia de publicación a recepción (ms)")
    ax2.set_title("Latencia verificada en el suscriptor (IC 95 % bootstrap)")
    ax2.set_ylim(0, 14.5)
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend(loc="upper right")
    ax2.text(0.5, -0.22, "Friedman: χ² = 3,44; p = 0,329 (sin diferencia significativa)", transform=ax2.transAxes, ha="center", fontsize=9.5, color="#333333")

    fig.text(0.01, 0.01, source_text(), fontsize=8, color="#444444")
    fig.tight_layout(rect=[0, 0.06, 1, 0.92])
    fig.savefig(E / "B6_fig1.png", dpi=300)
    plt.close(fig)


def fig2(tidy):
    scen = ["E0", "E1", "E2", "E3"]
    labels = ["E0", "E1", "E2", "E3"]
    data = [[f(r["latency_ms"]) for r in tidy if r["scenario"] == s] for s in scen]
    colors = ["#c44e52", "#4c72b0", "#dd8452", "#55a868"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.6))
    fig.suptitle("Distribución de los 12 000 mensajes por escenario: latencia y sobrecarga (30 bloques)", fontsize=13, fontweight="bold")

    bp = ax1.boxplot(data, tick_labels=labels, patch_artist=True, showfliers=False, widths=0.6,
                     medianprops={"color": "#111111", "linewidth": 1.6})
    for patch, c in zip(bp["boxes"], colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.75)
    ax1.set_ylabel("Latencia de publicación a recepción (ms)")
    ax1.set_xlabel("Escenario")
    ax1.set_title("Distribución de latencia (mediana, Q1–Q3 y bigotes 1,5 RI)")
    ax1.grid(axis="y", alpha=0.3)
    ax1.legend([bp["boxes"][0]], ["3000 mensajes por escenario"], loc="upper right")

    ov = [[f(r["overhead_bytes"]) for r in tidy if r["scenario"] == s] for s in scen]
    bp2 = ax2.boxplot(ov, tick_labels=labels, patch_artist=True, showfliers=False, widths=0.6,
                      medianprops={"color": "#111111", "linewidth": 1.6})
    for patch, c in zip(bp2["boxes"], colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.75)
    ax2.set_ylabel("Sobrecarga respecto a la carga de aplicación (bytes)")
    ax2.set_xlabel("Escenario")
    ax2.set_title("Distribución de sobrecarga (bytes)")
    ax2.grid(axis="y", alpha=0.3)
    ax2.legend([bp2["boxes"][0]], ["Incluye wire_bytes + ack_bytes − app_bytes"], loc="upper left")

    fig.text(0.01, 0.01, source_text(), fontsize=8, color="#444444")
    fig.tight_layout(rect=[0, 0.06, 1, 0.92])
    fig.savefig(E / "B6_fig2.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    res = read_csv(E / "B5_resultados.csv")
    tidy = read_csv(E / "datos" / "procesados" / "tidy_mensajes.csv")
    fig1(res)
    fig2(tidy)
    print("B6_fig1.png y B6_fig2.png generadas; registros:", len(tidy))
