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
    with open(DADOS_DIR / "bolsas_fapesp_serie_historica.json", encoding="utf-8") as f:
        fapesp_marcos = json.load(f)
    with open(DADOS_DIR / "magisterio_superior_marcos_normativos.json", encoding="utf-8") as f:
        mag_marcos = json.load(f)
    with open(DADOS_DIR / "progressao_titular_historico.json", encoding="utf-8") as f:
        prog_titular = json.load(f)
    with open(DADOS_DIR / "paulistas_cruesp_marcos.json", encoding="utf-8") as f:
        paulistas_marcos = json.load(f)
    with open(DADOS_DIR / "outras_carreiras_federais.json", encoding="utf-8") as f:
        outras_carreiras = json.load(f)
    with open(DADOS_DIR / "dadosjusbr_trfs_mensal.json", encoding="utf-8") as f:
        _dj_raw = json.load(f)
    _dj_por_ano = {}
    for _r in _dj_raw:
        _dj_por_ano.setdefault(_r["mes"][:4], []).append(_r)
    dadosjusbr_anual = {}
    for _ano, _rows in _dj_por_ano.items():
        _tot_m = sum(_r["membros_ativos"] for _r in _rows)
        dadosjusbr_anual[_ano] = round(
            sum(_r["total_media"] * _r["membros_ativos"] for _r in _rows) / _tot_m, 2
        )
    dadosjusbr_meses = {_r["mes"] for _r in _dj_raw}
    with open(DADOS_DIR / "catalogo_documentos.json", encoding="utf-8") as f:
        catalogo = json.load(f)
    with open(DADOS_DIR / "parlamentares_cotas_anual.json", encoding="utf-8") as f:
        _cotas_cong = json.load(f)
    senado_ceaps = {ano: v["media_mensal_por_parlamentar"] for ano, v in _cotas_cong["senado_ceaps_anual"].items()}
    camara_ceap = {ano: v["media_mensal_por_parlamentar"] for ano, v in _cotas_cong["camara_ceap_anual"].items()}

    meses = [r["mes"] for r in serie]
    fator_por_mes = {r["mes"]: r["fator_deflacao"] for r in serie}

    # Séries históricas step-function para outras carreiras e teto (1995-2026)
    teto_stf = build_step_series(meses, [
        ("1995-02", 8000.00), ("2002-06", 12720.00), ("2004-02", 19115.19),
        ("2005-01", 21500.00), ("2006-01", 24500.00), ("2009-09", 25725.00),
        ("2010-02", 26723.13), ("2013-01", 28059.29), ("2014-01", 29462.25),
        ("2015-01", 33763.00), ("2019-01", 39293.32), ("2023-04", 41650.92),
        ("2024-02", 44008.52), ("2025-02", 46366.19),
    ])
    parlamentares = build_step_series(meses, [
        ("1995-02", 8000.00), ("2003-02", 12847.20), ("2007-05", 16512.09),
        ("2011-02", 26723.13), ("2015-02", 33763.00), ("2023-01", 39293.32),
        ("2023-04", 41650.92), ("2024-02", 44008.52), ("2025-02", 46366.19),
    ])
    juiz_procurador = build_step_series(meses, [
        ("1995-02", 6859.00), ("2002-06", 10905.81), ("2004-02", 16388.91),
        ("2005-01", 18433.63), ("2006-01", 21005.69), ("2010-02", 22911.74),
        ("2013-01", 24057.33), ("2014-01", 25260.20), ("2015-01", 28947.55),
        ("2019-01", 33689.11), ("2023-04", 35710.42), ("2024-02", 37731.80),
        ("2025-02", 39753.21),
    ])
    juiz_substituto = build_step_series(meses, [
        ("1995-02", 6516.05), ("2002-06", 10360.52), ("2004-02", 15569.46),
        ("2005-01", 17511.94), ("2006-01", 19955.40), ("2010-02", 21766.15),
        ("2013-01", 22854.47), ("2014-01", 23997.19), ("2015-01", 27500.17),
        ("2019-01", 32004.65), ("2023-04", 33924.90), ("2024-02", 35845.21),
        ("2025-02", 37765.55),
    ])
    auditor_inic = build_step_series(meses, [
        ("2008-07", 12535.36), ("2010-07", 13600.00), ("2015-01", 15743.64),
        ("2017-01", 16220.30), ("2019-01", 21029.09), ("2023-05", 22921.71),
        ("2025-06", 24984.66), ("2026-04", 27283.25),
    ])

    for i, r in enumerate(serie):
        f = r["fator_deflacao"]
        mes = r["mes"]
        # Curva auditável Juiz Federal (+Penduricalhos):
        #   2014-09 a 2017-12: Subsídio Titular + Auxílio-Moradia (R$ 4.377,73) + Auxílio-Alimentação PJU (R$ 799 / R$ 884)
        #   2018-01 a 2026-09: Média anual ponderada por membros ativos nos TRFs 1-6 (DadosJusBr / CNJ), suavizando picos sazonais
        if mes in dadosjusbr_meses:
            juiz_pend_nom = dadosjusbr_anual[mes[:4]]
        elif "2014-09" <= mes <= "2017-12" and juiz_procurador[i]:
            aux_moradia = 4377.73
            aux_alim_pju = 799.00 if mes < "2016-01" else 884.00
            juiz_pend_nom = round(juiz_procurador[i] + aux_moradia + aux_alim_pju, 2)
        else:
            juiz_pend_nom = None
        ano_str = mes[:4]
        if ano_str in senado_ceaps and parlamentares[i]:
            aux_mor_sen = 3800.00 if mes < "2015-01" else 5500.00
            senador_pend_nom = round(parlamentares[i] + aux_mor_sen + senado_ceaps[ano_str], 2)
        else:
            senador_pend_nom = None
        if ano_str in camara_ceap and parlamentares[i]:
            aux_mor_dep = 3000.00 if mes < "2013-03" else (3800.00 if mes < "2015-02" else 4253.00)
            deputado_pend_nom = round(parlamentares[i] + aux_mor_dep + camara_ceap[ano_str], 2)
        else:
            deputado_pend_nom = None
        r["outras"] = {
            "teto_stf_nom": teto_stf[i],
            "teto_stf_real": round(teto_stf[i] * f, 2) if teto_stf[i] else None,
            "parlamentares_nom": parlamentares[i],
            "parlamentares_real": round(parlamentares[i] * f, 2) if parlamentares[i] else None,
            "senador_pend_nom": senador_pend_nom,
            "senador_pend_real": round(senador_pend_nom * f, 2) if senador_pend_nom else None,
            "deputado_pend_nom": deputado_pend_nom,
            "deputado_pend_real": round(deputado_pend_nom * f, 2) if deputado_pend_nom else None,
            "juiz_proc_nom": juiz_procurador[i],
            "juiz_proc_real": round(juiz_procurador[i] * f, 2) if juiz_procurador[i] else None,
            "juiz_subst_nom": juiz_substituto[i],
            "juiz_subst_real": round(juiz_substituto[i] * f, 2) if juiz_substituto[i] else None,
            "juiz_pend_nom": juiz_pend_nom,
            "juiz_pend_real": round(juiz_pend_nom * f, 2) if juiz_pend_nom else None,
            "auditor_inic_nom": auditor_inic[i],
            "auditor_inic_real": round(auditor_inic[i] * f, 2) if auditor_inic[i] else None,
            "sm_real": round(r["salario_minimo"] * f, 2),
        }

    payload = {
        "serie": serie,
        "aux_marcos": aux_marcos,
        "bolsas_marcos": bolsas_marcos,
        "fapesp_marcos": fapesp_marcos,
        "mag_marcos": mag_marcos,
        "prog_titular": prog_titular,
        "paulistas_marcos": paulistas_marcos,
        "outras_carreiras": outras_carreiras,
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
        <p class="subtitle">Magistério Superior Federal, Estaduais Paulistas, Carreiras Públicas e Salário Mínimo • <span id="docCount"></span> documentos públicos</p>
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
        <label>
          Quinquênios Juiz Titular (5% / 5 anos, máx. 35%)
          <select id="quinquenioJuiz" style="background:#0f172a;color:#f1f5f9;border:1px solid #334155;border-radius:6px;padding:6px 10px;font-size:0.88rem;">
            <option value="0">0% (sem ATS)</option>
            <option value="0.10">10% (10 anos)</option>
            <option value="0.15">15% (15 anos)</option>
            <option value="0.20">20% (20 anos)</option>
            <option value="0.25">25% (25 anos)</option>
            <option value="0.30">30% (30 anos)</option>
            <option value="0.35" selected>35% (máx. 35+ anos, até teto STF)</option>
          </select>
        </label>
      </div>
    </section>

    <section class="kpis" id="kpis"></section>

    <section class="card">
      <h2 id="tituloGrafico">Evolução Salarial Real (R$ constantes de Nov/2026) — Docentes, Carreiras Federais, Teto e Salário Mínimo</h2>
      <p class="hint">Clique nos itens da legenda para mostrar ou ocultar séries. Faixas sombreadas indicam cada presidência; cargos de topo incluem máximo de anuênio/quinquênio (35%) quando vigente.</p>
      <div class="chart-main"><canvas id="chartPrincipal"></canvas></div>
    </section>

    <section class="card">
      <h2 id="tituloBolsas">Bolsas de Pesquisa — CAPES/CNPq vs. FAPESP &amp; Salário Mínimo (R$ Reais de Nov/2026)</h2>
      <p class="hint">Comparação entre bolsas federais (CAPES/CNPq), bolsas estaduais paulistas (FAPESP Nível I) e Salário Mínimo. Também alterna entre Real e Nominal pelo botão no topo.</p>
      <div class="chart-main" style="height:440px;"><canvas id="chartBolsas"></canvas></div>
    </section>

    <section class="card">
      <h2>Tabelas de Referência e Marcos Normativos</h2>
      <div class="tabs">
        <button class="tab active" onclick="showTab('tabMag', this)">Magistério Federal</button>
        <button class="tab" onclick="showTab('tabOutras', this)">Outras Carreiras Federais</button>
        <button class="tab" onclick="showTab('tabPaul', this)">Estaduais Paulistas</button>
        <button class="tab" onclick="showTab('tabTit', this)">Tempo até Titular</button>
        <button class="tab" onclick="showTab('tabAux', this)">Auxílio-Alimentação</button>
        <button class="tab" onclick="showTab('tabBol', this)">Bolsas CAPES/CNPq</button>
        <button class="tab" onclick="showTab('tabFapesp', this)">Bolsas FAPESP</button>
      </div>
      <div id="tabMag"></div>
      <div id="tabOutras" class="hidden"></div>
      <div id="tabPaul" class="hidden"></div>
      <div id="tabTit" class="hidden"></div>
      <div id="tabAux" class="hidden"></div>
      <div id="tabBol" class="hidden"></div>
      <div id="tabFapesp" class="hidden"></div>
    </section>

    <footer>
      Fontes oficiais: Planalto (Leis 7.596/87 a 15.141/25), IBGE SIDRA (IPCA), BCB (Salário Mínimo), DRH/USP, CAPES, CNPq e FAPESP.
    </footer>
  </div>

  <script>
    const DATA = {data_json};
    document.getElementById('docCount').textContent = DATA.total_docs;

    const fmtBRL = v => v == null ? '—' : v.toLocaleString('pt-BR', {{ style: 'currency', currency: 'BRL' }});
    const fmtPct = v => (v >= 0 ? '+' : '') + v.toFixed(1).replace('.', ',') + '%';

    let modoReal = true;
    let charts = {{}};

    const PRESIDENCIAS = [
      {{ nome: 'Itamar',    ini: '1994-07', fim: '1994-12', cor: 'rgba(148, 163, 184, 0.14)' }},
      {{ nome: 'FHC I',     ini: '1995-01', fim: '1998-12', cor: 'rgba(56, 189, 248, 0.07)' }},
      {{ nome: 'FHC II',    ini: '1999-01', fim: '2002-12', cor: 'rgba(14, 165, 233, 0.11)' }},
      {{ nome: 'Lula I',    ini: '2003-01', fim: '2006-12', cor: 'rgba(251, 113, 133, 0.07)' }},
      {{ nome: 'Lula II',   ini: '2007-01', fim: '2010-12', cor: 'rgba(244, 63, 94, 0.11)' }},
      {{ nome: 'Dilma I',   ini: '2011-01', fim: '2014-12', cor: 'rgba(239, 68, 68, 0.06)' }},
      {{ nome: 'Dilma II',  ini: '2015-01', fim: '2016-08', cor: 'rgba(220, 38, 38, 0.11)' }},
      {{ nome: 'Temer',     ini: '2016-09', fim: '2018-12', cor: 'rgba(251, 191, 36, 0.08)' }},
      {{ nome: 'Bolsonaro', ini: '2019-01', fim: '2022-12', cor: 'rgba(34, 197, 94, 0.08)' }},
      {{ nome: 'Lula III',  ini: '2023-01', fim: '2026-12', cor: 'rgba(239, 68, 68, 0.09)' }}
    ];

    const presidenciaBgPlugin = {{
      id: 'presidenciaBg',
      beforeDatasetsDraw(chart) {{
        const {{ ctx, chartArea, scales }} = chart;
        if (!chartArea || !scales.x) return;
        const labels = chart.data.labels || [];
        if (!labels.length) return;
        const {{ top, bottom, left, right }} = chartArea;
        ctx.save();
        PRESIDENCIAS.forEach(p => {{
          let i0 = labels.findIndex(m => m >= p.ini);
          if (i0 === -1) return;
          let i1 = -1;
          for (let j = labels.length - 1; j >= 0; j--) {{
            if (labels[j] <= p.fim) {{ i1 = j; break; }}
          }}
          if (i1 === -1 || i1 < i0) return;
          const x0 = Math.max(left, scales.x.getPixelForValue(i0));
          const x1 = Math.min(right, scales.x.getPixelForValue(i1));
          if (x1 <= x0) return;
          ctx.fillStyle = p.cor;
          ctx.fillRect(x0, top, x1 - x0, bottom - top);
          ctx.strokeStyle = 'rgba(148, 163, 184, 0.25)';
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(x0, top);
          ctx.lineTo(x0, bottom);
          ctx.stroke();
          if (x1 - x0 > 34) {{
            ctx.fillStyle = 'rgba(226, 232, 240, 0.78)';
            ctx.font = '600 11px -apple-system, BlinkMacSystemFont, sans-serif';
            ctx.textAlign = 'center';
            ctx.fillText(p.nome, (x0 + x1) / 2, top + 14);
          }}
        }});
        ctx.restore();
      }}
    }};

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
      ['tabMag', 'tabOutras', 'tabPaul', 'tabTit', 'tabAux', 'tabBol', 'tabFapesp'].forEach(t => document.getElementById(t).classList.add('hidden'));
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

      let hf = '<table><thead><tr><th>Vigência</th><th>IC</th><th>Mestrado I (MS-I)</th><th>Doutorado I (DR-I)</th><th>Pós-Doutorado (PD)</th><th>Norma</th></tr></thead><tbody>';
      DATA.fapesp_marcos.forEach(b => {{
        hf += `<tr><td>${{b.vigencia}}</td><td>${{fmtBRL(b.ic)}}</td><td>${{fmtBRL(b.mestrado)}}</td><td>${{fmtBRL(b.doutorado)}}</td><td>${{fmtBRL(b.posdoc)}}</td><td>${{b.norma}}</td></tr>`;
      }});
      document.getElementById('tabFapesp').innerHTML = hf + '</tbody></table>';
    }}

    function update() {{
      const ini = document.getElementById('mesInicio').value;
      const fim = document.getElementById('mesFim').value;
      const incAux = document.getElementById('incluirAux').checked;
      const pctQuinq = parseFloat(document.getElementById('quinquenioJuiz').value);
      const rows = DATA.serie.filter(r => r.mes >= ini && r.mes <= fim);
      if (rows.length < 2) return;

      const r0 = rows[0], r1 = rows[rows.length - 1];
      const k = modoReal ? (incAux ? 'real_com_aux' : 'real_sem_aux') : (incAux ? 'bruto_com_aux' : 'bruto_sem_aux');
      const vInic0 = r0.iniciante_doutor[k], vInic1 = r1.iniciante_doutor[k];
      const vTit0 = r0.titular_doutor[k], vTit1 = r1.titular_doutor[k];
      const vTeto1 = modoReal ? r1.outras.teto_stf_real : r1.outras.teto_stf_nom;
      const vSM1 = modoReal ? r1.outras.sm_real : r1.salario_minimo;

      document.getElementById('tituloGrafico').textContent = modoReal
        ? 'Evolução Salarial REAL (R$ constantes de Nov/2026) — Carreira Docente, Outros Entes Federais, Teto e Salário Mínimo'
        : 'Evolução Salarial NOMINAL (R$ correntes) — Carreira Docente, Outros Entes Federais, Teto e Salário Mínimo';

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

      Object.values(charts).forEach(c => c.destroy());
      charts = {{}};

      const opts = {{
        responsive: true, maintainAspectRatio: false,
        interaction: {{ mode: 'index', intersect: false }},
        plugins: {{
          legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12, font: {{ size: 11 }} }} }}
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
            {{ label: 'Juiz Fed. (+Penduricalhos Auditáveis: PJU 2014–17 / Média Anual DadosJusBr 2018–26)', data: rows.map(r => modoReal ? r.outras.juiz_pend_real : r.outras.juiz_pend_nom), borderColor: '#f43f5e', borderDash: [8, 4], borderWidth: 2.2, pointRadius: 0, order: 1 }},
            {{ label: 'Senador (+Aux. Moradia + CEAPS Média Anual 2008–26)', data: rows.map(r => modoReal ? r.outras.senador_pend_real : r.outras.senador_pend_nom), borderColor: '#ea580c', borderDash: [8, 4], borderWidth: 2.0, pointRadius: 0, order: 1 }},
            {{ label: 'Deputado Fed. (+Aux. Moradia + CEAP Média Anual 2009–26)', data: rows.map(r => modoReal ? r.outras.deputado_pend_real : r.outras.deputado_pend_nom), borderColor: '#f59e0b', borderDash: [4, 4], borderWidth: 2.0, pointRadius: 0, order: 1 }},
            {{ label: 'Teto Constitucional (STF)', data: rows.map(r => modoReal ? r.outras.teto_stf_real : r.outras.teto_stf_nom), borderColor: 'rgba(248, 113, 113, 0.72)', borderDash: [6, 4], borderWidth: 1.5, pointRadius: 0, order: 2 }},
            {{ label: 'Deputados Fed. / Senadores', data: rows.map(r => modoReal ? r.outras.parlamentares_real : r.outras.parlamentares_nom), borderColor: 'rgba(251, 146, 60, 0.68)', borderDash: [3, 3], borderWidth: 1.4, pointRadius: 0, order: 2 }},
            {{ label: `Juiz Fed. Titular (+${{Math.round(pctQuinq*100)}}% ATS, até teto) / Proc. MPF`, data: rows.map(r => {{
              const base = modoReal ? r.outras.juiz_proc_real : r.outras.juiz_proc_nom;
              const teto = modoReal ? r.outras.teto_stf_real : r.outras.teto_stf_nom;
              if (base == null) return null;
              const comAts = base * (1 + pctQuinq);
              return teto ? Math.min(comAts, teto) : comAts;
            }}), borderColor: 'rgba(236, 72, 153, 0.72)', borderWidth: 1.6, pointRadius: 0, order: 2 }},
            {{ label: 'Juiz Fed. Substituto (Ingresso)', data: rows.map(r => modoReal ? r.outras.juiz_subst_real : r.outras.juiz_subst_nom), borderColor: 'rgba(20, 184, 166, 0.72)', borderDash: [5, 3], borderWidth: 1.5, pointRadius: 0, order: 2 }},
            {{ label: 'Auditor-Fiscal RFB (Inicial)', data: rows.map(r => modoReal ? r.outras.auditor_inic_real : r.outras.auditor_inic_nom), borderColor: 'rgba(192, 132, 252, 0.72)', borderWidth: 1.5, pointRadius: 0, order: 2 }},
            {{ label: '★ Docente Federal Titular (DE, c/ ATS até 1999)', data: rows.map(r => r.titular_doutor[k]), borderColor: '#38bdf8', backgroundColor: 'rgba(56, 189, 248, 0.10)', borderWidth: 4.5, pointRadius: 0, pointHoverRadius: 6, order: 0 }},
            {{ label: 'USP/CRUESP MS-6 Titular (RDIDP +35% quinquênio)', data: rows.map(r => r.paulistas_rdidp ? (modoReal ? r.paulistas_rdidp.ms6_real : r.paulistas_rdidp.ms6) : null), borderColor: 'rgba(129, 140, 248, 0.78)', borderWidth: 1.7, pointRadius: 0, order: 2 }},
            {{ label: '★ Docente Federal Iniciante Doutor (DE)', data: rows.map(r => r.iniciante_doutor[k]), borderColor: '#fbbf24', backgroundColor: 'rgba(251, 191, 36, 0.10)', borderWidth: 4.5, pointRadius: 0, pointHoverRadius: 6, order: 0 }},
            {{ label: 'USP/CRUESP MS-3.1 Doutor I (RDIDP)', data: rows.map(r => r.paulistas_rdidp ? (modoReal ? r.paulistas_rdidp.ms3_1_real : r.paulistas_rdidp.ms3_1) : null), borderColor: 'rgba(52, 211, 153, 0.78)', borderWidth: 1.7, pointRadius: 0, order: 2 }},
            {{ label: 'Salário Mínimo Nacional', data: rows.map(r => modoReal ? r.outras.sm_real : r.salario_minimo), borderColor: 'rgba(148, 163, 184, 0.68)', borderWidth: 1.4, pointRadius: 0, order: 2 }}
          ]
        }},
        plugins: [presidenciaBgPlugin],
        options: opts
      }});

      document.getElementById('tituloBolsas').textContent = modoReal
        ? 'Bolsas de Pesquisa — CAPES/CNPq vs. FAPESP & Salário Mínimo (R$ Reais de Nov/2026)'
        : 'Bolsas de Pesquisa — CAPES/CNPq vs. FAPESP & Salário Mínimo (R$ Nominais)';

      charts.bolsas = new Chart(document.getElementById('chartBolsas'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'CAPES/CNPq Pós-Doutorado', data: rows.map(r => modoReal ? r.bolsa_posdoc_real : r.bolsa_posdoc), borderColor: '#c084fc', borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'FAPESP Pós-Doutorado (tracejado)', data: rows.map(r => r.fapesp ? (modoReal ? r.fapesp.posdoc_real : r.fapesp.posdoc) : null), borderColor: '#c084fc', borderDash: [6, 4], borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'CAPES/CNPq Doutorado', data: rows.map(r => modoReal ? r.bolsa_doutorado_real : r.bolsa_doutorado), borderColor: '#fb7185', borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'FAPESP Doutorado I (tracejado)', data: rows.map(r => r.fapesp ? (modoReal ? r.fapesp.doutorado_real : r.fapesp.doutorado) : null), borderColor: '#fb7185', borderDash: [6, 4], borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'CAPES/CNPq Mestrado', data: rows.map(r => modoReal ? r.bolsa_mestrado_real : r.bolsa_mestrado), borderColor: '#fbbf24', borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'FAPESP Mestrado I (tracejado)', data: rows.map(r => r.fapesp ? (modoReal ? r.fapesp.mestrado_real : r.fapesp.mestrado) : null), borderColor: '#fbbf24', borderDash: [6, 4], borderWidth: 2.5, pointRadius: 0 }},
            {{ label: 'CAPES/CNPq IC', data: rows.map(r => modoReal ? r.bolsa_ic_real : r.bolsa_ic), borderColor: '#34d399', borderWidth: 2.2, pointRadius: 0 }},
            {{ label: 'FAPESP IC (tracejado)', data: rows.map(r => r.fapesp && r.fapesp.ic != null ? (modoReal ? r.fapesp.ic_real : r.fapesp.ic) : null), borderColor: '#34d399', borderDash: [6, 4], borderWidth: 2.2, pointRadius: 0 }},
            {{ label: 'Salário Mínimo Nacional (Referência)', data: rows.map(r => modoReal ? r.outras.sm_real : r.salario_minimo), borderColor: '#94a3b8', borderDash: [2, 2], borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        plugins: [presidenciaBgPlugin],
        options: {{ ...opts, plugins: {{ legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12, font: {{ size: 11 }} }} }} }} }}
      }});
    }}

    ['mesInicio', 'mesFim', 'incluirAux', 'quinquenioJuiz'].forEach(id => document.getElementById(id).addEventListener('change', update));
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
