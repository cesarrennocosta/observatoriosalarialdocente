#!/usr/bin/env python3
"""
Gera o dashboard interativo simplificado (sistema/dashboard.html e index.html)
com um grande gráfico principal unificado (Real <-> Nominal em 1 clique),
incluindo Docentes Federais, Estaduais Paulistas, Outras Carreiras Federais,
Teto Constitucional, Salário Mínimo e pontos de Universidades Privadas.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DADOS_DIR = BASE_DIR / "dados"
SISTEMA_DIR = BASE_DIR / "sistema"


def build_step_series(meses: list[str], marcos: list[tuple[str, float | None]]) -> list[float | None]:
    """Constrói série mensal step-function a partir de marcos (YYYY-MM, valor)."""
    out = []
    for mes in meses:
        val = None
        for vig, v in marcos:
            if vig <= mes:
                val = v
            else:
                break
        out.append(val)
    return out


def main():
    with open(DADOS_DIR / "magisterio_superior_serie_mensal.json", encoding="utf-8") as f:
        serie = json.load(f)
    with open(DADOS_DIR / "auxilio_alimentacao_serie_historica.json", encoding="utf-8") as f:
        aux_marcos = json.load(f)
    with open(DADOS_DIR / "bolsas_capes_cnpq_serie_historica.json", encoding="utf-8") as f:
        bolsas_marcos = json.load(f)
    with open(DADOS_DIR / "magisterio_superior_marcos_normativos.json", encoding="utf-8") as f:
        mag_marcos = json.load(f)
    with open(DADOS_DIR / "progressao_titular_historico.json", encoding="utf-8") as f:
        prog_titular = json.load(f)
    with open(DADOS_DIR / "paulistas_cruesp_marcos.json", encoding="utf-8") as f:
        paulistas_marcos = json.load(f)
    with open(DADOS_DIR / "privadas_referencia_marcos.json", encoding="utf-8") as f:
        privadas_marcos = json.load(f)
    with open(DADOS_DIR / "outras_carreiras_federais.json", encoding="utf-8") as f:
        outras_carreiras = json.load(f)
    with open(DADOS_DIR / "catalogo_documentos.json", encoding="utf-8") as f:
        catalogo = json.load(f)

    meses = [r["mes"] for r in serie]
    fator_por_mes = {r["mes"]: r["fator_deflacao"] for r in serie}

    # Séries históricas step-function para outras carreiras e teto (1995-2026)
    teto_stf = build_step_series(meses, [
        ("1995-02", 8000.00), ("2005-01", 21500.00), ("2006-01", 24500.00),
        ("2009-09", 25725.00), ("2010-02", 26723.13), ("2013-01", 28059.29),
        ("2014-01", 29462.25), ("2015-01", 33763.00), ("2019-01", 39293.32),
        ("2023-04", 41650.92), ("2024-02", 44008.52), ("2025-02", 46366.19),
    ])
    parlamentares = build_step_series(meses, [
        ("1995-02", 8000.00), ("2003-02", 12847.20), ("2007-05", 16512.09),
        ("2011-02", 26723.13), ("2015-02", 33763.00), ("2023-01", 39293.32),
        ("2023-04", 41650.92), ("2024-02", 44008.52), ("2025-02", 46366.19),
    ])
    juiz_procurador = build_step_series(meses, [
        ("2005-01", 18433.63), ("2006-01", 21005.69), ("2010-02", 22911.74),
        ("2013-01", 24057.33), ("2014-01", 25260.20), ("2015-01", 28947.55),
        ("2019-01", 33689.11), ("2023-04", 35710.42), ("2024-02", 37731.80),
        ("2025-02", 39753.21),
    ])
    auditor_inic = build_step_series(meses, [
        ("2008-07", 12535.36), ("2010-07", 13600.00), ("2015-01", 15743.64),
        ("2017-01", 16220.30), ("2019-01", 21029.09), ("2023-05", 22921.71),
        ("2025-06", 24984.66), ("2026-04", 27283.25),
    ])

    for i, r in enumerate(serie):
        f = r["fator_deflacao"]
        r["outras"] = {
            "teto_stf_nom": teto_stf[i],
            "teto_stf_real": round(teto_stf[i] * f, 2) if teto_stf[i] else None,
            "parlamentares_nom": parlamentares[i],
            "parlamentares_real": round(parlamentares[i] * f, 2) if parlamentares[i] else None,
            "juiz_proc_nom": juiz_procurador[i],
            "juiz_proc_real": round(juiz_procurador[i] * f, 2) if juiz_procurador[i] else None,
            "auditor_inic_nom": auditor_inic[i],
            "auditor_inic_real": round(auditor_inic[i] * f, 2) if auditor_inic[i] else None,
            "sm_real": round(r["salario_minimo"] * f, 2),
        }

    # Pontos privados (Iniciais vs. Titulares/Associados) com valor nominal e real
    pontos_privados_inic = [
        {"mes": "2018-06", "label": "FGV CPDOC Adjunto (2018)", "nom": 13347.77},
        {"mes": "2018-08", "label": "PUC-Rio Assistente I (2018)", "nom": 11980.75},
        {"mes": "2022-06", "label": "FGV RI Agregado II (2022)", "nom": 8707.48},
        {"mes": "2022-08", "label": "PUC-Rio Assistente I (2022)", "nom": 13157.44},
        {"mes": "2023-06", "label": "PUC-Rio Assistente I (2023)", "nom": 14183.24},
        {"mes": "2025-06", "label": "FGV RI Agregado II (2025)", "nom": 10650.21},
    ]
    pontos_privados_tit = [
        {"mes": "2022-08", "label": "PUC-Rio Associado (2022)", "nom": 15815.00},
        {"mes": "2023-06", "label": "PUC-Rio Associado (2023)", "nom": 17048.57},
    ]
    for lst in (pontos_privados_inic, pontos_privados_tit):
        for pt in lst:
            pt["real"] = round(pt["nom"] * fator_por_mes.get(pt["mes"], 1.0), 2)

    payload = {
        "serie": serie,
        "aux_marcos": aux_marcos,
        "bolsas_marcos": bolsas_marcos,
        "mag_marcos": mag_marcos,
        "prog_titular": prog_titular,
        "paulistas_marcos": paulistas_marcos,
        "privadas_marcos": privadas_marcos,
        "outras_carreiras": outras_carreiras,
        "pontos_privados_inic": pontos_privados_inic,
        "pontos_privados_tit": pontos_privados_tit,
        "total_docs": len(catalogo),
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Observatório do Salário Docente — Brasil (1994–2026)</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #0f172a;
      --card: #1e293b;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #38bdf8;
      --green: #34d399;
      --amber: #fbbf24;
      --rose: #fb7185;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 20px;
    }}
    .container {{ max-width: 1400px; margin: 0 auto; }}
    header {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 16px; margin-bottom: 18px; border-bottom: 1px solid var(--border); padding-bottom: 14px;
    }}
    h1 {{ font-size: 1.55rem; font-weight: 700; color: #fff; }}
    .subtitle {{ color: var(--muted); font-size: 0.88rem; margin-top: 2px; }}
    .controls {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
      gap: 14px; background: var(--card); border: 1px solid var(--border);
      border-radius: 10px; padding: 12px 18px; margin-bottom: 16px;
    }}
    .controls-group {{ display: flex; flex-wrap: wrap; gap: 16px; align-items: center; }}
    label {{ font-size: 0.82rem; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }}
    input[type="month"] {{
      background: #0f172a; color: var(--text); border: 1px solid var(--border);
      border-radius: 6px; padding: 6px 10px; font-size: 0.88rem;
    }}
    .check-label {{ flex-direction: row; align-items: center; gap: 8px; cursor: pointer; color: var(--text); font-size: 0.88rem; }}
    .btn-toggle {{
      background: var(--accent); color: #0f172a; border: none; border-radius: 8px;
      padding: 10px 18px; font-size: 0.9rem; font-weight: 700; cursor: pointer;
      transition: opacity 0.15s;
    }}
    .btn-toggle:hover {{ opacity: 0.9; }}
    .btn-toggle.nominal {{ background: var(--amber); }}
    .kpis {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px; margin-bottom: 16px;
    }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }}
    .kpi .label {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
    .kpi .value {{ font-size: 1.35rem; font-weight: 700; margin-top: 4px; color: #fff; }}
    .kpi .delta {{ font-size: 0.82rem; margin-top: 3px; color: var(--muted); }}
    .pos {{ color: var(--green); }}
    .neg {{ color: var(--rose); }}
    .card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px; margin-bottom: 18px;
    }}
    .card h2 {{ font-size: 1.05rem; margin-bottom: 6px; color: #e2e8f0; }}
    .card .hint {{ font-size: 0.8rem; color: var(--muted); margin-bottom: 12px; }}
    .chart-main {{ position: relative; height: 520px; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(520px, 1fr)); gap: 18px; }}
    .chart-sub {{ position: relative; height: 300px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; margin-top: 10px; }}
    th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; }}
    .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
    .tab {{
      background: #0f172a; color: var(--muted); border: 1px solid var(--border);
      padding: 6px 12px; border-radius: 6px; cursor: pointer; font-size: 0.82rem;
    }}
    .tab.active {{ background: var(--accent); color: #0f172a; font-weight: 600; border-color: var(--accent); }}
    .hidden {{ display: none; }}
    footer {{ margin-top: 20px; color: var(--muted); font-size: 0.78rem; text-align: center; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Observatório do Salário Docente (1994–2026)</h1>
        <p class="subtitle">Magistério Superior Federal, Estaduais Paulistas, Privadas de Referência, Carreiras Públicas e Salário Mínimo • <span id="docCount"></span> documentos públicos</p>
      </div>
      <button id="btnModo" class="btn-toggle" onclick="toggleModo()">Modo: Valores Reais (IPCA Nov/2026) — Clique p/ Nominal</button>
    </header>

    <section class="controls">
      <div class="controls-group">
        <label>
          Mês Inicial
          <input type="month" id="mesInicio" value="1994-07" min="1994-07" max="2026-12" />
        </label>
        <label>
          Mês Final
          <input type="month" id="mesFim" value="2026-12" min="1994-07" max="2026-12" />
        </label>
        <label class="check-label">
          <input type="checkbox" id="incluirAux" checked />
          Incluir Auxílio-Alimentação (Docentes Federais)
        </label>
      </div>
    </section>

    <section class="kpis" id="kpis"></section>

    <section class="card">
      <h2 id="tituloGrafico">Evolução Salarial Real (R$ constantes de Nov/2026) — Docentes, Carreiras Federais, Teto e Salário Mínimo</h2>
      <p class="hint">Clique nos itens da legenda para mostrar ou ocultar séries. Os pontos isolados representam referências públicas de universidades privadas (FGV e PUC-Rio).</p>
      <div class="chart-main"><canvas id="chartPrincipal"></canvas></div>
    </section>

    <section class="grid-2">
      <div class="card">
        <h2>Bolsas CAPES/CNPq — Poder de Compra Real (R$ Nov/2026)</h2>
        <div class="chart-sub"><canvas id="chartBolsas"></canvas></div>
      </div>
      <div class="card">
        <h2>Previdência Federal — RPPS Sem Teto (EC 103) vs. RPC + Funpresp-Exe</h2>
        <div class="chart-sub"><canvas id="chartPrevidencia"></canvas></div>
      </div>
    </section>

    <section class="card">
      <h2>Tabelas de Referência e Marcos Normativos</h2>
      <div class="tabs">
        <button class="tab active" onclick="showTab('tabMag', this)">Magistério Federal</button>
        <button class="tab" onclick="showTab('tabOutras', this)">Outras Carreiras Federais</button>
        <button class="tab" onclick="showTab('tabPaul', this)">Estaduais Paulistas</button>
        <button class="tab" onclick="showTab('tabPriv', this)">Privadas (FGV, PUCs, Mackenzie)</button>
        <button class="tab" onclick="showTab('tabTit', this)">Tempo até Titular</button>
        <button class="tab" onclick="showTab('tabAux', this)">Auxílio-Alimentação</button>
        <button class="tab" onclick="showTab('tabBol', this)">Bolsas CAPES/CNPq</button>
      </div>
      <div id="tabMag"></div>
      <div id="tabOutras" class="hidden"></div>
      <div id="tabPaul" class="hidden"></div>
      <div id="tabPriv" class="hidden"></div>
      <div id="tabTit" class="hidden"></div>
      <div id="tabAux" class="hidden"></div>
      <div id="tabBol" class="hidden"></div>
    </section>

    <footer>
      Fontes oficiais: Planalto (Leis 7.596/87 a 15.141/25, EC 103/19, Lei 12.618/12), IBGE SIDRA (IPCA), BCB (Salário Mínimo), DRH/USP, CAPES, CNPq e editais públicos (FGV, PUC-Rio, CCTs Sinpro).
    </footer>
  </div>

  <script>
    const DATA = {data_json};
    document.getElementById('docCount').textContent = DATA.total_docs;

    const fmtBRL = v => v == null ? '—' : v.toLocaleString('pt-BR', {{ style: 'currency', currency: 'BRL' }});
    const fmtPct = v => (v >= 0 ? '+' : '') + v.toFixed(1).replace('.', ',') + '%';

    let modoReal = true;
    let charts = {{}};

    function toggleModo() {{
      modoReal = !modoReal;
      const btn = document.getElementById('btnModo');
      if (modoReal) {{
        btn.textContent = 'Modo: Valores Reais (IPCA Nov/2026) — Clique p/ Nominal';
        btn.classList.remove('nominal');
      }} else {{
        btn.textContent = 'Modo: Valores Nominais (R$ correntes) — Clique p/ Real';
        btn.classList.add('nominal');
      }}
      update();
    }}

    function showTab(id, btn) {{
      ['tabMag', 'tabOutras', 'tabPaul', 'tabPriv', 'tabTit', 'tabAux', 'tabBol'].forEach(t => document.getElementById(t).classList.add('hidden'));
      document.getElementById(id).classList.remove('hidden');
      document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
    }}

    function renderTables() {{
      let h1 = '<table><thead><tr><th>Vigência</th><th>Norma</th><th>Titular DE (VB+Grat+RT)</th><th>Iniciante Doutor DE</th><th>Iniciante Graduado DE</th></tr></thead><tbody>';
      DATA.mag_marcos.forEach(m => {{
        const t = m.titular_doutor.vb + m.titular_doutor.grat + m.titular_doutor.rt;
        const id = m.iniciante_doutor.vb + m.iniciante_doutor.grat + m.iniciante_doutor.rt;
        const ig = m.iniciante_grad.vb + m.iniciante_grad.grat + m.iniciante_grad.rt;
        h1 += `<tr><td>${{m.vigencia}}</td><td>${{m.norma}}</td><td>${{fmtBRL(t)}}</td><td>${{fmtBRL(id)}}</td><td>${{fmtBRL(ig)}}</td></tr>`;
      }});
      document.getElementById('tabMag').innerHTML = h1 + '</tbody></table>';

      let ho = '<table><thead><tr><th>Carreira</th><th>Poder</th><th>1995</th><th>2006</th><th>2010</th><th>2013</th><th>2015</th><th>2019</th><th>2023</th><th>2026</th><th>Base Normativa</th></tr></thead><tbody>';
      DATA.outras_carreiras.forEach(c => {{
        ho += `<tr><td>${{c.carreira}}</td><td>${{c.poder}}</td><td>${{fmtBRL(c.ano_1995)}}</td><td>${{fmtBRL(c.ano_2006)}}</td><td>${{fmtBRL(c.ano_2010)}}</td><td>${{fmtBRL(c.ano_2013)}}</td><td>${{fmtBRL(c.ano_2015)}}</td><td>${{fmtBRL(c.ano_2019)}}</td><td>${{fmtBRL(c.ano_2023)}}</td><td>${{fmtBRL(c.ano_2026)}}</td><td>${{c.norma}}</td></tr>`;
      }});
      document.getElementById('tabOutras').innerHTML = ho + '</tbody></table>';

      let hp = '<table><thead><tr><th>Vigência</th><th>MS-3.1 (Doutor I - RDIDP)</th><th>MS-6 (Titular - RDIDP)</th><th>Fonte Oficial (DRH/USP)</th></tr></thead><tbody>';
      DATA.paulistas_marcos.forEach(p => {{
        hp += `<tr><td>${{p.vigencia}}</td><td>${{fmtBRL(p.ms3_1)}}</td><td>${{fmtBRL(p.ms6)}}</td><td>${{p.fonte}}</td></tr>`;
      }});
      document.getElementById('tabPaul').innerHTML = hp + '</tbody></table>';

      let hpr = '<table><thead><tr><th>Instituição / Referência</th><th>Ano</th><th>Regime</th><th>Cargo</th><th>Valor Mensal Ref.</th><th>Hora-Aula</th><th>Fonte</th></tr></thead><tbody>';
      DATA.privadas_marcos.forEach(p => {{
        hpr += `<tr><td>${{p.instituicao}}</td><td>${{p.ano}}</td><td>${{p.regime}}</td><td>${{p.cargo}}</td><td>${{fmtBRL(p.valor_mensal_brl)}}</td><td>${{fmtBRL(p.valor_hora_aula_brl)}}</td><td>${{p.fonte}}</td></tr>`;
      }});
      document.getElementById('tabPriv').innerHTML = hpr + '</tbody></table>';

      let ht = '<table><thead><tr><th>Período</th><th>Norma</th><th>Ingresso (Doutor)</th><th>Promoção</th><th>Tempo até Titular</th><th>Detalhamento</th></tr></thead><tbody>';
      DATA.prog_titular.forEach(p => {{
        const tempo = p.promocao_para_titular ? `${{p.tempo_minimo_anos}} anos` : `${{p.tempo_minimo_anos}} anos (teto ${{p.tempo_teto_carreira_anos}} + 2 anos concurso)`;
        ht += `<tr><td>${{p.periodo}}</td><td>${{p.norma}}</td><td>${{p.ingresso_doutor}}</td><td>${{p.promocao_para_titular ? 'Sim' : 'Não (concurso)'}}</td><td>${{tempo}}</td><td>${{p.detalhes}}</td></tr>`;
      }});
      document.getElementById('tabTit').innerHTML = ht + '</tbody></table>';

      let h2 = '<table><thead><tr><th>Vigência</th><th>Valor Mensal</th><th>Unificado</th><th>Norma</th></tr></thead><tbody>';
      DATA.aux_marcos.forEach(a => {{
        h2 += `<tr><td>${{a.vigencia}}</td><td>${{fmtBRL(a.valor)}}</td><td>${{a.unificado ? 'Sim' : 'Regional/Ref.'}}</td><td>${{a.norma}}</td></tr>`;
      }});
      document.getElementById('tabAux').innerHTML = h2 + '</tbody></table>';

      let h3 = '<table><thead><tr><th>Vigência</th><th>IC</th><th>Mestrado</th><th>Doutorado</th><th>Pós-Doutorado</th><th>Norma</th></tr></thead><tbody>';
      DATA.bolsas_marcos.forEach(b => {{
        h3 += `<tr><td>${{b.vigencia}}</td><td>${{fmtBRL(b.ic)}}</td><td>${{fmtBRL(b.mestrado)}}</td><td>${{fmtBRL(b.doutorado)}}</td><td>${{fmtBRL(b.posdoc)}}</td><td>${{b.norma}}</td></tr>`;
      }});
      document.getElementById('tabBol').innerHTML = h3 + '</tbody></table>';
    }}

    function update() {{
      const ini = document.getElementById('mesInicio').value;
      const fim = document.getElementById('mesFim').value;
      const incAux = document.getElementById('incluirAux').checked;
      const rows = DATA.serie.filter(r => r.mes >= ini && r.mes <= fim);
      if (rows.length < 2) return;

      const r0 = rows[0], r1 = rows[rows.length - 1];
      const k = modoReal ? (incAux ? 'real_com_aux' : 'real_sem_aux') : (incAux ? 'bruto_com_aux' : 'bruto_sem_aux');
      const vInic0 = r0.iniciante_doutor[k], vInic1 = r1.iniciante_doutor[k];
      const vTit0 = r0.titular_doutor[k], vTit1 = r1.titular_doutor[k];
      const vTeto1 = modoReal ? r1.outras.teto_stf_real : r1.outras.teto_stf_nom;
      const vSM1 = modoReal ? r1.outras.sm_real : r1.salario_minimo;

      document.getElementById('tituloGrafico').textContent = modoReal
        ? 'Evolução Salarial REAL (R$ constantes de Nov/2026) — Carreira Docente, Outros Entes Federais, Teto, Salário Mínimo e Privadas'
        : 'Evolução Salarial NOMINAL (R$ correntes) — Carreira Docente, Outros Entes Federais, Teto, Salário Mínimo e Privadas';

      document.getElementById('kpis').innerHTML = `
        <div class="kpi">
          <div class="label">Docente Iniciante Doutor DE (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(vInic1)}}</div>
          <div class="delta ${{(vInic1/vInic0 - 1) >= 0 ? 'pos' : 'neg'}}">${{fmtPct((vInic1/vInic0 - 1)*100)}} vs ${{r0.mes}} (${{fmtBRL(vInic0)}})</div>
        </div>
        <div class="kpi">
          <div class="label">Docente Titular Doutor DE (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(vTit1)}}</div>
          <div class="delta ${{(vTit1/vTit0 - 1) >= 0 ? 'pos' : 'neg'}}">${{fmtPct((vTit1/vTit0 - 1)*100)}} vs ${{r0.mes}} (${{fmtBRL(vTit0)}})</div>
        </div>
        <div class="kpi">
          <div class="label">Teto Constitucional STF (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(vTeto1)}}</div>
          <div class="delta">Titular DE = ${{(vTit1 / vTeto1 * 100).toFixed(1)}}% do teto</div>
        </div>
        <div class="kpi">
          <div class="label">Salário Mínimo (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(vSM1)}}</div>
          <div class="delta">Iniciante = ${{(vInic1 / vSM1).toFixed(1)}} SM • Titular = ${{(vTit1 / vSM1).toFixed(1)}} SM</div>
        </div>
        <div class="kpi">
          <div class="label">Tempo até Titular (Doutor)</div>
          <div class="value">19 anos</div>
          <div class="delta">1994: 8a • 2006: 16a • 2013+: 19a</div>
        </div>
      `;

      const labels = rows.map(r => r.mes);
      const mapPriv = (pts) => {{
        const byMes = {{}};
        pts.forEach(p => {{ byMes[p.mes] = modoReal ? p.real : p.nom; }});
        return labels.map(m => byMes[m] ?? null);
      }};
      const labelPriv = (pts, m) => {{
        const f = pts.find(p => p.mes === m);
        return f ? f.label : '';
      }};

      Object.values(charts).forEach(c => c.destroy());
      charts = {{}};

      const opts = {{
        responsive: true, maintainAspectRatio: false,
        interaction: {{ mode: 'index', intersect: false }},
        plugins: {{
          legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12, font: {{ size: 11 }} }} }},
          tooltip: {{
            callbacks: {{
              afterLabel: (ctx) => {{
                if (ctx.datasetIndex === 8) return labelPriv(DATA.pontos_privados_inic, ctx.label);
                if (ctx.datasetIndex === 9) return labelPriv(DATA.pontos_privados_tit, ctx.label);
                return '';
              }}
            }}
          }}
        }},
        scales: {{
          x: {{ ticks: {{ color: '#94a3b8', maxTicksLimit: 14 }}, grid: {{ color: '#1e293b' }} }},
          y: {{ ticks: {{ color: '#94a3b8' }}, grid: {{ color: '#334155' }} }}
        }}
      }};

      charts.principal = new Chart(document.getElementById('chartPrincipal'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'Teto Constitucional (STF)', data: rows.map(r => modoReal ? r.outras.teto_stf_real : r.outras.teto_stf_nom), borderColor: '#f87171', borderDash: [6, 4], borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Deputados Fed. / Senadores', data: rows.map(r => modoReal ? r.outras.parlamentares_real : r.outras.parlamentares_nom), borderColor: '#fb923c', borderDash: [3, 3], borderWidth: 1.8, pointRadius: 0 }},
            {{ label: 'Juiz Fed. Titular / Procurador MPF', data: rows.map(r => modoReal ? r.outras.juiz_proc_real : r.outras.juiz_proc_nom), borderColor: '#f472b6', borderWidth: 1.8, pointRadius: 0 }},
            {{ label: 'Auditor-Fiscal RFB (Inicial)', data: rows.map(r => modoReal ? r.outras.auditor_inic_real : r.outras.auditor_inic_nom), borderColor: '#c084fc', borderWidth: 1.8, pointRadius: 0 }},
            {{ label: 'Docente Federal Titular (DE)', data: rows.map(r => r.titular_doutor[k]), borderColor: '#38bdf8', borderWidth: 3, pointRadius: 0 }},
            {{ label: 'USP/CRUESP MS-6 Titular (RDIDP)', data: rows.map(r => r.paulistas_rdidp ? (modoReal ? r.paulistas_rdidp.ms6_real : r.paulistas_rdidp.ms6) : null), borderColor: '#818cf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Docente Federal Iniciante Doutor (DE)', data: rows.map(r => r.iniciante_doutor[k]), borderColor: '#fbbf24', borderWidth: 3, pointRadius: 0 }},
            {{ label: 'USP/CRUESP MS-3.1 Doutor I (RDIDP)', data: rows.map(r => r.paulistas_rdidp ? (modoReal ? r.paulistas_rdidp.ms3_1_real : r.paulistas_rdidp.ms3_1) : null), borderColor: '#34d399', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Privadas (Pontos): Iniciante Doutor (FGV / PUC-Rio)', data: mapPriv(DATA.pontos_privados_inic), borderColor: '#2dd4bf', backgroundColor: '#2dd4bf', showLine: false, pointRadius: 6, pointHoverRadius: 9, pointStyle: 'circle' }},
            {{ label: 'Privadas (Pontos): Associado/Sênior (PUC-Rio)', data: mapPriv(DATA.pontos_privados_tit), borderColor: '#e879f9', backgroundColor: '#e879f9', showLine: false, pointRadius: 7, pointHoverRadius: 10, pointStyle: 'rectRot' }},
            {{ label: 'Salário Mínimo Nacional', data: rows.map(r => modoReal ? r.outras.sm_real : r.salario_minimo), borderColor: '#94a3b8', borderWidth: 1.8, pointRadius: 0 }}
          ]
        }},
        options: opts
      }});

      charts.bolsas = new Chart(document.getElementById('chartBolsas'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'Pós-Doutorado Real', data: rows.map(r => r.bolsa_posdoc_real), borderColor: '#a78bfa', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Doutorado Real', data: rows.map(r => r.bolsa_doutorado_real), borderColor: '#fb7185', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Mestrado Real', data: rows.map(r => r.bolsa_mestrado_real), borderColor: '#fbbf24', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'IC Real', data: rows.map(r => r.bolsa_ic_real), borderColor: '#34d399', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: {{ ...opts, plugins: {{ legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12 }} }} }} }}
      }});

      const rowsPrev = rows.filter(r => r.mes >= '2013-02');
      charts.previdencia = new Chart(document.getElementById('chartPrevidencia'), {{
        type: 'line',
        data: {{
          labels: rowsPrev.map(r => r.mes),
          datasets: [
            {{ label: 'Titular: RPPS Sem Teto (EC 103)', data: rowsPrev.map(r => r.previdencia.titular_doutor.rpps_sem_teto), borderColor: '#fb7185', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Titular: RPPS + Funpresp 8,5%', data: rowsPrev.map(r => r.previdencia.titular_doutor.total_desconto_rpc), borderColor: '#38bdf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Titular: Adicional União (+8,5%)', data: rowsPrev.map(r => r.previdencia.titular_doutor.funpresp_uniao_patronal), borderColor: '#34d399', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: {{ ...opts, plugins: {{ legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12 }} }} }} }}
      }});
    }}

    ['mesInicio', 'mesFim', 'incluirAux'].forEach(id => document.getElementById(id).addEventListener('change', update));
    renderTables();
    update();
  </script>
</body>
</html>
"""

    out = SISTEMA_DIR / "dashboard.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_content)
    out_root = BASE_DIR / "index.html"
    with open(out_root, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"Dashboard simplificado gerado: {out} e {out_root} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
