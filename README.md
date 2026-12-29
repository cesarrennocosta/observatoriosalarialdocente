# Observatório do Salário — Magistério Superior Federal & Bolsas CAPES/CNPq (1994–2026)

Sistema de coleta documental, estruturação de séries históricas e avaliação da evolução salarial nominal e real dos docentes do **Magistério Superior Público Federal**, dos **adicionais/benefícios** (GAE, GED, GEMAS, Retribuição por Titulação e Auxílio-Alimentação) e das **bolsas CAPES e CNPq** a partir da entrada do **Plano Real (julho de 1994)** até **dezembro de 2026**.

## Estrutura do Projeto

- `documentos/` — Acervo de **56 documentos públicos oficiais** coletados:
  - `documentos/01_legislacao_magisterio_superior/` — Leis, Decretos, Medidas Provisórias e Anexos de tabelas do Planalto (1987–2025: Lei 7.596/87, Dec. 94.664/87, Lei Del. 13/92, Lei 8.880/94, MP 583/94, MP 1.151/95, Lei 9.678/98, MP 2.229-43/01, Lei 10.302/01, Lei 10.405/02, Lei 11.087/05, Lei 11.344/06, Lei 11.784/08, Lei 12.772/12, Lei 12.863/13, Lei 13.325/16, MP 1.170/23, Lei 14.673/23, MP 1.286/24, Lei 15.141/25 e seus anexos oficiais).
  - `documentos/02_auxilio_alimentacao/` — Lei 8.460/92, Decretos 969/93, 1.181/94 e 3.887/01.
  - `documentos/03_bolsas_capes_cnpq/` — Portaria CAPES nº 33/2023 (PDF oficial do DOU).
  - `documentos/04_tabelas_e_indices_economicos/` — Série mensal oficial do IPCA (IBGE SIDRA t/1737 v/2266, 1994-07 a 2026-11) e Salário Mínimo (Banco Central SGS 1619, 1994-07 a 2026-12).
- `dados/` — Bases estruturadas em CSV e JSON:
  - `dados/gerar_base_dados.py` — Script reprodutível que gera toda a base mensal (390 meses).
  - `dados/magisterio_superior_serie_mensal.csv` e `.json` — Série mensal completa (nominal, real deflacionado pelo IPCA para nov/2026, salários mínimos, componentes e bolsas).
  - `dados/magisterio_superior_marcos_normativos.json` — Marcos legislativos da carreira docente (DE).
  - `dados/auxilio_alimentacao_serie_historica.csv` e `.json` — Histórico do auxílio-alimentação federal (1994–2026).
  - `dados/bolsas_capes_cnpq_serie_historica.csv` e `.json` — Histórico das bolsas CAPES/CNPq (IC, Mestrado, Doutorado, Pós-Doutorado).
  - `dados/ipca_e_salario_minimo_mensal.csv` — IPCA e Salário Mínimo mensais.
  - `dados/catalogo_documentos.json` — Inventário dos 56 arquivos coletados.
- `sistema/` — Motor de avaliação e visualização:
  - `sistema/avaliador.py` — Avaliador via linha de comando (CLI) para análise de poder de compra, picos/vales reais, impacto do auxílio-alimentação e razão bolsas/docente.
  - `sistema/gerar_dashboard.py` e `sistema/dashboard.html` — Dashboard interativo HTML5 (Chart.js) offline com filtros de perfil, período e componentes.

## Como Executar

1. **Regerar a base de dados consolidada:**
   ```bash
   python3 dados/gerar_base_dados.py
   ```

2. **Executar avaliação via CLI:**
   ```bash
   python3 sistema/avaliador.py --perfil titular_doutor
   python3 sistema/avaliador.py --perfil iniciante_doutor --inicio 1994-07 --fim 2026-12
   python3 sistema/avaliador.py --perfil iniciante_doutor --sem-auxilio --json
   ```

3. **Abrir o Dashboard Interativo:**
   Abra o arquivo `sistema/dashboard.html` diretamente no navegador (ou sirva localmente com `python3 -m http.server 8000` e acesse `http://localhost:8000/sistema/dashboard.html`).
