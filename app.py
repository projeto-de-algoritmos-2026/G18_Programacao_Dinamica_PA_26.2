from flask import Flask, render_template, flash, redirect, request, url_for
from algorithm import Tarefa, otimizar_intervalos
from copy import copy
from uuid import uuid4

app = Flask(__name__)
app.secret_key = "senha-secreta-wow"

DIAS_SEMANA = [
    "Segunda",
    "Terça",
    "Quarta",
    "Quinta",
    "Sexta",
    "Sábado",
    "Domingo",
]

PRESETS: dict[str, list[Tarefa]] = {
    "contraexemplo_guloso": [
        Tarefa(id="p1-1", titulo="Estudar Grafos", dia="Segunda", inicio="08:00", fim="11:00", peso=5),
        Tarefa(id="p1-2", titulo="Armadilha Gulosa (Maior Peso Único)", dia="Segunda", inicio="10:00", fim="14:00", peso=11),
        Tarefa(id="p1-3", titulo="Implementar PD em Python", dia="Segunda", inicio="11:00", fim="15:00", peso=8),
        Tarefa(id="p1-4", titulo="Revisão Encostada (15:00)", dia="Segunda", inicio="15:00", fim="17:00", peso=4),
    ],
    "semana_engenharia": [
        Tarefa(id="p2-1", titulo="Monitoria de Algoritmos", dia="Segunda", inicio="08:00", fim="10:00", peso=7),
        Tarefa(id="p2-2", titulo="Lab de Estruturas de Dados", dia="Segunda", inicio="10:00", fim="12:00", peso=8),
        Tarefa(id="p2-3", titulo="Evento Paralelo Conflitante", dia="Segunda", inicio="09:00", fim="11:30", peso=10),
        Tarefa(id="p2-4", titulo="Projeto Arquitetura Web", dia="Quarta", inicio="14:00", fim="16:00", peso=9),
        Tarefa(id="p2-5", titulo="Sobreposição Total (14:30-15:30)", dia="Quarta", inicio="14:30", fim="15:30", peso=6),
        Tarefa(id="p2-6", titulo="Simulado Final", dia="Quarta", inicio="16:00", fim="18:00", peso=7),
        Tarefa(id="p2-7", titulo="Ensaio da Apresentação", dia="Sexta", inicio="19:00", fim="21:00", peso=10),
    ],
}

tarefas_em_memoria: list[Tarefa] = [copy(t) for t in PRESETS["contraexemplo_guloso"]]

@app.route("/", methods=["GET"])
def index():
    resultados_por_dia = []
    peso_total_geral = 0
    total_aceitas = 0
    total_rejeitadas = 0

    for dia in DIAS_SEMANA:
        tarefas_dia = [t for t in tarefas_em_memoria if t.dia == dia]
        if not tarefas_dia:
            continue

        resultado = otimizar_intervalos(tarefas_dia)
        resultados_por_dia.append({"dia": dia, **resultado})
        peso_total_geral += resultado["peso_total"]
        total_aceitas += len(resultado["aceitas"])
        total_rejeitadas += len(resultado["rejeitadas"])

    return render_template(
        "index.html",
        dias_semana=DIAS_SEMANA,
        resultados_por_dia=resultados_por_dia,
        peso_total_geral=peso_total_geral,
        total_aceitas=total_aceitas,
        total_rejeitadas=total_rejeitadas
    )

@app.route("/adicionar", methods=["POST"])
def adicionar():
    dia = request.form.get("dia", "Segunda").strip()
    if dia not in DIAS_SEMANA:
        dia = "Segunda"

    peso_raw = request.form.get("peso", "").strip()
    if not peso_raw.isdigit():
        flash("O peso deve ser um número inteiro positivo.", "erro")
        return redirect(url_for("index"))

    try:
        nova_tarefa = Tarefa(
            id=uuid4().hex[:8],
            titulo=request.form.get("titulo", ""),
            dia=dia,
            inicio=request.form.get("inicio", ""),
            fim=request.form.get("fim", ""),
            peso=int(peso_raw),
        )
    except ValueError as erro:
        flash(str(erro), "erro")
        return redirect(url_for("index"))

    tarefas_em_memoria.append(nova_tarefa)
    flash(f"Tarefa '{nova_tarefa.titulo}' adicionada em {nova_tarefa.dia}.", "sucesso")
    return redirect(url_for("index"))

@app.route("/remover/<task_id>", methods=["POST"])
def remover(task_id: str):
    tarefas_em_memoria[:] = [t for t in tarefas_em_memoria if t.id != task_id]
    flash("Tarefa removida da agenda.", "info")
    return redirect(url_for("index"))

@app.route("/preset/<nome>", methods=["POST"])
def carregar_preset(nome: str):
    if nome not in PRESETS:
        flash("Preset não encontrado.", "erro")
        return redirect(url_for("index"))

    tarefas_em_memoria[:] = [copy(t) for t in PRESETS[nome]]
    flash("Exemplo carregado com sucesso!", "sucesso")
    return redirect(url_for("index"))

@app.route("/limpar", methods=["POST"])
def limpar():
    tarefas_em_memoria.clear()
    flash("Agenda limpa. Adicione tarefas ou carregue um exemplo.", "info")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)