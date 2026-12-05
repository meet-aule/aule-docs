"""Genera la figura vectorial del protocolo. Requiere Matplotlib."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

salida = Path(__file__).resolve().parent / "cobertura.pdf"
escenarios = [
    ("A", [(1, 1)] * 21 + [(0, 0)] * 9),
    ("B", [(1, 1)] * 12 + [(1, 0)] * 9 + [(0, 1)] * 9),
]
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "pdf.fonttype": 42})
fig, paneles = plt.subplots(2, 1, figsize=(5.6, 2.34))
fig.subplots_adjust(left=0.145, right=0.976, bottom=0.22, top=0.85, hspace=0.94)
tinta = "#175a69"
for ax, (letra, sesiones) in zip(paneles, escenarios):
    aportan = sum(any(par) for par in sesiones)
    assert len(sesiones) == 30 and sum(sum(par) for par in sesiones) == 42
    assert [sum(par[i] for par in sesiones) for i in range(2)] == [21, 21]
    assert aportan == {"A": 21, "B": 30}[letra]
    ax.set_title(f"{letra}    {aportan} de 30 escolares aportan algún par",
                 loc="left", fontsize=10, pad=3, fontweight="bold")
    for escolar, sesiones_persona in enumerate(sesiones):
        for sesion, evaluable in enumerate(sesiones_persona):
            ax.plot(escolar + (escolar // 5) * 0.34, 1 - sesion, marker="o", ms=5.1,
                    markerfacecolor=tinta if evaluable else "white",
                    markeredgecolor=tinta if evaluable else "#737373", markeredgewidth=0.75)
    ax.set_xlim(-0.6, 31.3)
    ax.set_ylim(-0.5, 1.5)
    ax.set_yticks([1, 0], ["Sesión 1", "Sesión 2"])
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=6, labelsize=8)
    for spine in ax.spines.values():
        spine.set_visible(False)
claves = [Line2D([], [], linestyle="none", marker="o", color=color, markerfacecolor=fondo,
                 markersize=5.8, markeredgewidth=0.8, label=texto)
          for color, fondo, texto in [(tinta, tinta, "Par evaluable"),
                                       ("#737373", "white", "Reserva sin par")]]
fig.legend(handles=claves, loc="lower center", ncol=2, frameon=False,
           columnspacing=2, handletextpad=0.15, fontsize=8)
fig.savefig(salida, metadata={"Title": "Cobertura por escolar y por sesión en dos escenarios ficticios",
                             "CreationDate": None, "ModDate": None})
plt.close(fig)
