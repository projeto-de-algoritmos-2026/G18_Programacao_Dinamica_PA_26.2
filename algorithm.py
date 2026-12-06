from bisect import bisect_right
from dataclasses import dataclass, field, replace

def converte_hhmm_para_minutos(horario:str) -> int:
    string_horario = horario.strip().split(':')
    if len(string_horario) != 2:
        raise ValueError(f"Formato de horário invalido.")

    horas = int(string_horario[0])
    minutos = int(string_horario[1])

    if not (0<=horas<=23 and 0<=minutos<=59):
        raise ValueError(f"Horario fora do intervalo valido.")

    return (horas * 60) + minutos

@dataclass
class Tarefa:
    id: str
    titulo: str
    inicio: str
    fim: str
    peso: int
    dia: str = "Segunda-Feira"
    status: str = "pendente"
    inicio_min: int = field(init=False)
    fim_min: int = field(init=False)

    def __post_init__(self) -> None:
        self.titulo = self.titulo.strip()
        if not self.titulo:
            raise ValueError("O título da tarefa não pode ser vazio.")
        if self.peso <= 0:
            raise ValueError("O peso deve ser um inteiro positivo.")

        self.inicio_min = converte_hhmm_para_minutos(self.inicio)
        self.fim_min = converte_hhmm_para_minutos(self.fim)

        if self.fim_min <= self.inicio_min:
            raise ValueError("O horário de termino deve ser estritamente posterior ao início.")

    def to_dict(self) -> dict:
        return{
            'id'        : self.id,
            'titulo'    : self.titulo,
            'dia'       : self.dia,
            'inicio'    : self.inicio,
            'fim'       : self.fim,
            'peso'      : self.peso,
            'status'    : self.status
        }

def otimizar_intervalos(tarefas: list[Tarefa]) -> dict:
    if not tarefas:
        return {
            "aceitas": [],
            "rejeitadas": [],
            "todas_ordenadas": [],
            "peso_total": 0,
        }

    # 1. Ordena pelo horário de término -> O(n log n)
    ordenadas = sorted(tarefas, key=lambda t: (t.fim_min, t.inicio_min, str(t.id)))
    n = len(ordenadas)

    # 2. Pré-computa p[j] via busca binária -> O(n log n)
    finais = [t.fim_min for t in ordenadas]
    p = [bisect_right(finais, ordenadas[j].inicio_min) - 1 for j in range(n)]

    # 3. Tabela de Programação Dinâmica -> O(n)
    dp = [0] * n
    for j in range(n):
        peso_com_j = ordenadas[j].peso + (dp[p[j]] if p[j] != -1 else 0)
        peso_sem_j = dp[j - 1] if j > 0 else 0
        dp[j] = max(peso_com_j, peso_sem_j)

    # 4. Backtracking para reconstruir o subconjunto ótimo -> O(n)
    selecionadas_indices = set()
    j = n - 1
    while j >= 0:
        peso_com_j = ordenadas[j].peso + (dp[p[j]] if p[j] != -1 else 0)
        peso_sem_j = dp[j - 1] if j > 0 else 0
        if peso_com_j >= peso_sem_j:
            selecionadas_indices.add(j)
            j = p[j]
        else:
            j -= 1

    aceitas: list[Tarefa] = []
    rejeitadas: list[Tarefa] = []
    todas_ordenadas: list[Tarefa] = []

    for idx, tarefa in enumerate(ordenadas):
        if idx in selecionadas_indices:
            t_final = replace(tarefa, status="selecionada")
            aceitas.append(t_final)
        else:
            t_final = replace(tarefa, status="descartada")
            rejeitadas.append(t_final)
        todas_ordenadas.append(t_final)

    return {
        "aceitas": aceitas,
        "rejeitadas": rejeitadas,
        "todas_ordenadas": todas_ordenadas,
        "peso_total": dp[n - 1],
    }

if __name__ == "__main__":
    exemplo = [
        # --- TAREFAS QUE SERÃO ACEITAS (soma = 6 + 9 + 4 = 19 pts) ---
        Tarefa(id="1", titulo="Estudar Grafos", dia="Segunda", inicio="08:00", fim="11:00", peso=6),
        Tarefa(id="3", titulo="Implementar PD em Python", dia="Segunda", inicio="11:00", fim="15:00", peso=9),
        Tarefa(id="5", titulo="Revisão Encostada", dia="Segunda", inicio="15:00", fim="17:00", peso=4),

        # --- TAREFAS QUE SERÃO EXCLUÍDAS PELO ALGORITMO ---
        # 1) Armadilha gulosa: tem o maior peso isolado (12), mas conflita com id="1" e id="3" (que somam 15)
        Tarefa(id="2", titulo="Armadilha Gulosa (Reunião Longa)", dia="Segunda", inicio="10:00", fim="14:00", peso=12),

        # 2) Sobreposição total: cabe inteira dentro de id="3" (11:00 -> 15:00), mas vale menos
        Tarefa(id="4", titulo="Call Rápida (Sobreposição Total)", dia="Segunda", inicio="12:00", fim="13:00", peso=5),

        # 3) Conflito parcial no fim do dia: bate com id="5" (15:00 -> 17:00) e tem peso menor
        Tarefa(id="6", titulo="Conflito Parcial Tarde", dia="Segunda", inicio="16:00", fim="18:00", peso=3),
    ]

    res = otimizar_intervalos(exemplo)
    print(f"Peso máximo ótimo: {res['peso_total']} pts")
    for t in res["todas_ordenadas"]:
        marcador = "[SELECIONADA]" if t.status == "selecionada" else "[DESCARTADA]"
        print(f"{marcador} {t.dia} {t.inicio} -> {t.fim} | {t.titulo} (peso {t.peso})")