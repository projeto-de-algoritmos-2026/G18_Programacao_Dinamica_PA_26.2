# G18_Programacao_Dinamica_PA_26.2

---

### *Número da Lista*: 18  
### *Conteúdo da Disciplina*: Programação Dinâmica

---

## Estudantes

| Matrícula | Aluno |
|---|---|
| 251023282 | Josef Wojtyla Barros de Souza |
| 251020226 | Eduardo de Sousa Brito |

---

## Sobre o Projeto

Este projeto é uma aplicação web local em **Flask** que resolve o problema clássico de **Agendamento de Intervalos com Pesos (*Weighted Interval Scheduling*)** utilizando **Programação Dinâmica**.

### Como funciona?
1. **Cadastro e Exemplos (`Flask`)**: O usuário adiciona tarefas informando título, dia da semana, horário de início, horário de término e peso (prioridade/valor), ou carrega um dos presets prontos — incluindo o **contraexemplo guloso**, que demonstra por que escolher apenas o maior peso isolado gera um resultado subótimo ($15\text{ pts}$ vs. $17\text{ pts}$).
2. **Algoritmo de Programação Dinâmica**: Para cada dia da semana, [`algorithm.py`](algorithm.py) executa:
   - **Ordenação** das tarefas pelo horário de término em $O(n \log n)$.
   - **Busca Binária** (`bisect_right`) em $O(n \log n)$ para pré-computar $p(j)$, o índice da última tarefa compatível anterior à tarefa $j$.
   - **Tabela de PD** em $O(n)$ preenchendo os subproblemas ótimos com a recorrência:

     $$OPT(j) = \max\big(w_j + OPT(p(j)),\; OPT(j - 1)\big)$$

   - **Reconstrução (Backtracking)** em $O(n)$ para separar exatamente as tarefas selecionadas e as descartadas por conflito.
3. **Visualização na Agenda**: A interface exibe os totais gerais e separa as tarefas por dia, destacando em **verde** as tarefas selecionadas na sequência ótima e em **cinza** as descartadas.

---

## Vídeo de Apresentação

*(Adicionar link do vídeo após a gravação)*

## Estrutura do Projeto

- [`algorithm.py`](algorithm.py): Modelo `Tarefa` (validação e conversão `HH:MM` para minutos) e função `otimizar_intervalos` (Programação Dinâmica + reconstrução da solução).
- [`app.py`](app.py): Servidor Flask com as rotas (`/` , `/adicionar`, `/remover/<task_id>`, `/preset/<nome>`, `/limpar`) e presets em memória.
- [`templates/index.html`](templates/index.html) e [`static/style.css`](static/style.css): Formulário de cadastro, ações rápidas, alertas e visualização por dia das tarefas selecionadas e descartadas.
- [`requirements.txt`](requirements.txt): Dependências do projeto (`flask`).

---

## Como Rodar Passo a Passo

### Pré-requisitos
- **Python 3.10+** instalado.

### 1. Clonar o repositório
```bash
git clone https://github.com/projeto-de-algoritmos-2026/G18_Programacao_Dinamica_PA_26.2.git
cd G18_Programacao_Dinamica_PA_26.2
```

### 2. Criar o ambiente virtual (`.venv`)
```bash
python -m venv .venv
```
*(No Linux/macOS, caso necessário, utilize `python3 -m venv .venv`)*

### 3. Ativar o ambiente virtual
- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Windows (CMD):**
  ```cmd
  .\.venv\Scripts\activate.bat
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 4. Instalar as dependências
```bash
pip install -r requirements.txt
```

### 5. Iniciar a aplicação
```bash
python app.py
```
*(Ou, se preferir: `flask --app app run --debug`)*

Acesse no navegador: **http://127.0.0.1:5000**

---

## Testando o Algoritmo via Terminal

Com o ambiente virtual ativado, também é possível executar o exemplo embutido diretamente:
```bash
python algorithm.py
```
