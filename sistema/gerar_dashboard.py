#!/usr/bin/env python3
"""
Gera o dashboard interativo HTML5 (sistema/dashboard.html) com os dados
consolidados do Observatório do Salário (1994-2026).
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DADOS_DIR = BASE_DIR / "dados"
SISTEMA_DIR = BASE_DIR / "sistema"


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

    # Compactar série para o HTML (selecionar todos os 390 meses)
    payload = {
        "serie": serie,
        "aux_marcos": aux_marcos,
        "bolsas_marcos": bolsas_marcos,
        "mag_marcos": mag_marcos,
        "prog_titular": prog_titular,
        "paulistas_marcos": paulistas_marcos,
        "privadas_marcos": privadas_marcos,
        "outras_carreiras": outras_carreiras,
        "total_docs": len(catalogo),
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Observatório do Salário — Magistério Superior Federal &amp; Bolsas CAPES/CNPq (1994–2026)</title>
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
      --violet: #a78bfa;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
      padding: 24px;
    }}
    .container {{ max-width: 1360px; margin: 0 auto; }}
    header {{
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
      gap: 16px; margin-bottom: 24px; border-bottom: 1px solid var(--border); padding-bottom: 16px;
    }}
    h1 {{ font-size: 1.65rem; font-weight: 700; color: #fff; }}
    .subtitle {{ color: var(--muted); font-size: 0.92rem; margin-top: 4px; }}
    .controls {{
      display: flex; flex-wrap: wrap; gap: 12px; background: var(--card);
      border: 1px solid var(--border); border-radius: 10px; padding: 14px 18px; margin-bottom: 20px;
      align-items: center;
    }}
    label {{ font-size: 0.85rem; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }}
    select, input[type="month"] {{
      background: #0f172a; color: var(--text); border: 1px solid var(--border);
      border-radius: 6px; padding: 6px 10px; font-size: 0.9rem;
    }}
    .check-label {{ flex-direction: row; align-items: center; gap: 8px; cursor: pointer; margin-top: 14px; color: var(--text); }}
    .kpis {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 14px; margin-bottom: 22px;
    }}
    .kpi {{
      background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px;
    }}
    .kpi .label {{ font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
    .kpi .value {{ font-size: 1.45rem; font-weight: 700; margin-top: 6px; color: #fff; }}
    .kpi .delta {{ font-size: 0.85rem; margin-top: 4px; }}
    .pos {{ color: var(--green); }}
    .neg {{ color: var(--rose); }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(560px, 1fr)); gap: 18px; margin-bottom: 20px; }}
    .card {{
      background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 18px;
    }}
    .card h2 {{ font-size: 1.05rem; margin-bottom: 12px; color: #e2e8f0; }}
    .chart-box {{ position: relative; height: 340px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; margin-top: 10px; }}
    th, td {{ padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; }}
    .tabs {{ display: flex; gap: 8px; margin-bottom: 12px; }}
    .tab {{
      background: #0f172a; color: var(--muted); border: 1px solid var(--border);
      padding: 6px 14px; border-radius: 6px; cursor: pointer; font-size: 0.85rem;
    }}
    .tab.active {{ background: var(--accent); color: #0f172a; font-weight: 600; border-color: var(--accent); }}
    .hidden {{ display: none; }}
    footer {{ margin-top: 28px; color: var(--muted); font-size: 0.8rem; text-align: center; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Observatório do Salário — Magistério Superior Federal &amp; Bolsas CAPES/CNPq</h1>
        <p class="subtitle">Avaliação histórica a partir do Plano Real (Jul/1994 – Dez/2026) • Deflator: IPCA/IBGE (base Nov/2026) • <span id="docCount"></span> documentos públicos catalogados</p>
      </div>
    </header>

    <section class="controls">
      <label>
        Perfil Docente (Dedicação Exclusiva)
        <select id="perfilSelect">
          <option value="titular_doutor">Professor Titular (Doutorado - DE)</option>
          <option value="iniciante_doutor">Professor Iniciante Doutor (Adjunto A-1 / Assistente A - DE)</option>
          <option value="iniciante_grad">Professor Iniciante Graduado (Auxiliar 1 - DE)</option>
        </select>
      </label>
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
        Incluir Auxílio-Alimentação
      </label>
    </section>

    <section class="kpis" id="kpis"></section>

    <section class="grid-2">
      <div class="card">
        <h2>Evolução Salarial: Nominal vs. Real (R$ constantes de Nov/2026)</h2>
        <div class="chart-box"><canvas id="chartRealNominal"></canvas></div>
      </div>
      <div class="card">
        <h2>Composição Nominal da Remuneração (VB + Gratificação + RT + Auxílio)</h2>
        <div class="chart-box"><canvas id="chartComposicao"></canvas></div>
      </div>
      <div class="card">
        <h2>Bolsas CAPES/CNPq — Poder de Compra Real (R$ de Nov/2026)</h2>
        <div class="chart-box"><canvas id="chartBolsas"></canvas></div>
      </div>
      <div class="card">
        <h2>Poder de Compra em Salários Mínimos &amp; Razão Bolsa Doutorado / Docente</h2>
        <div class="chart-box"><canvas id="chartSM"></canvas></div>
      </div>
      <div class="card">
        <h2>Tempo Mínimo na Carreira (Doutor): Teto por Progressão vs. Acesso a Titular (Anos)</h2>
        <div class="chart-box"><canvas id="chartTitular"></canvas></div>
      </div>
      <div class="card">
        <h2>Federal (DE) vs. Estaduais Paulistas (USP/CRUESP - RDIDP) em R$ Reais (2011–2026)</h2>
        <div class="chart-box"><canvas id="chartPaulistas"></canvas></div>
      </div>
      <div class="card">
        <h2>Descontos Previdenciários (RPPS Pré-2013 vs. RPC + Funpresp-Exe + Aporte União)</h2>
        <div class="chart-box"><canvas id="chartPrevidencia"></canvas></div>
      </div>
      <div class="card">
        <h2>Comparativo 2026: Docentes vs. Outras Carreiras Públicas Federais (R$)</h2>
        <div class="chart-box"><canvas id="chartCarreiras"></canvas></div>
      </div>
    </section>

    <section class="card">
      <h2>Marcos Normativos e Séries Históricas</h2>
      <div class="tabs">
        <button class="tab active" onclick="showTab('tabMag', this)">Magistério Superior (1994–2026)</button>
        <button class="tab" onclick="showTab('tabOutras', this)">Outras Carreiras Federais</button>
        <button class="tab" onclick="showTab('tabPaul', this)">Estaduais Paulistas (USP/CRUESP)</button>
        <button class="tab" onclick="showTab('tabPriv', this)">Privadas de Referência (FGV, PUCs, Mackenzie)</button>
        <button class="tab" onclick="showTab('tabTit', this)">Tempo até Titular</button>
        <button class="tab" onclick="showTab('tabAux', this)">Auxílio-Alimentação Federal</button>
        <button class="tab" onclick="showTab('tabBol', this)">Bolsas CAPES &amp; CNPq</button>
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
      Fontes primárias: Planalto (Leis 7.596/87, 8.460/92, 9.678/98, 10.405/02, 11.087/05, 11.344/06, 11.784/08, 12.772/12, 13.325/16, 14.673/23, 15.141/25), IBGE SIDRA (IPCA 1737/2266), Banco Central (SGS 1619), CAPES e CNPq.
    </footer>
  </div>

  <script>
    const DATA = {data_json};
    document.getElementById('docCount').textContent = DATA.total_docs;

    const fmtBRL = v => v.toLocaleString('pt-BR', {{ style: 'currency', currency: 'BRL' }});
    const fmtPct = v => (v >= 0 ? '+' : '') + v.toFixed(2).replace('.', ',') + '%';

    let charts = {{}};

    function destroyCharts() {{
      Object.values(charts).forEach(c => c.destroy());
      charts = {{}};
    }}

    function showTab(id, btn) {{
      ['tabMag', 'tabOutras', 'tabPaul', 'tabPriv', 'tabTit', 'tabAux', 'tabBol'].forEach(t => document.getElementById(t).classList.add('hidden'));
      document.getElementById(id).classList.remove('hidden');
      document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
    }}

    function renderTables() {{
      // Magistério
      let h1 = '<table><thead><tr><th>Vigência</th><th>Norma</th><th>Titular DE (VB + Grat + RT)</th><th>Iniciante Doutor DE</th><th>Iniciante Graduado DE</th></tr></thead><tbody>';
      DATA.mag_marcos.forEach(m => {{
        const t = m.titular_doutor.vb + m.titular_doutor.grat + m.titular_doutor.rt;
        const id = m.iniciante_doutor.vb + m.iniciante_doutor.grat + m.iniciante_doutor.rt;
        const ig = m.iniciante_grad.vb + m.iniciante_grad.grat + m.iniciante_grad.rt;
        h1 += `<tr><td>${{m.vigencia}}</td><td>${{m.norma}}</td><td>${{fmtBRL(t)}}</td><td>${{fmtBRL(id)}}</td><td>${{fmtBRL(ig)}}</td></tr>`;
      }});
      h1 += '</tbody></table>';
      document.getElementById('tabMag').innerHTML = h1;

      // Outras Carreiras Federais
      let ho = '<table><thead><tr><th>Carreira</th><th>Poder</th><th>1995</th><th>2006</th><th>2010</th><th>2013</th><th>2015</th><th>2019</th><th>2023</th><th>2026</th><th>Base Normativa</th></tr></thead><tbody>';
      DATA.outras_carreiras.forEach(c => {{
        const f = v => v ? fmtBRL(v) : '—';
        ho += `<tr><td>${{c.carreira}}</td><td>${{c.poder}}</td><td>${{f(c.ano_1995)}}</td><td>${{f(c.ano_2006)}}</td><td>${{f(c.ano_2010)}}</td><td>${{f(c.ano_2013)}}</td><td>${{f(c.ano_2015)}}</td><td>${{f(c.ano_2019)}}</td><td>${{f(c.ano_2023)}}</td><td>${{f(c.ano_2026)}}</td><td>${{c.norma}}</td></tr>`;
      }});
      ho += '</tbody></table>';
      document.getElementById('tabOutras').innerHTML = ho;

      // Estaduais Paulistas
      let hp = '<table><thead><tr><th>Vigência</th><th>MS-3.1 (Doutor I - RDIDP)</th><th>MS-6 (Titular - RDIDP)</th><th>Documento Oficial (DRH/USP)</th></tr></thead><tbody>';
      DATA.paulistas_marcos.forEach(p => {{
        hp += `<tr><td>${{p.vigencia}}</td><td>${{fmtBRL(p.ms3_1)}}</td><td>${{fmtBRL(p.ms6)}}</td><td>${{p.fonte}}</td></tr>`;
      }});
      hp += '</tbody></table>';
      document.getElementById('tabPaul').innerHTML = hp;

      // Privadas de Referência
      let hpr = '<table><thead><tr><th>Instituição / Referência</th><th>Ano</th><th>Regime</th><th>Cargo</th><th>Valor Mensal Ref.</th><th>Hora-Aula</th><th>Fonte</th></tr></thead><tbody>';
      DATA.privadas_marcos.forEach(p => {{
        const vm = p.valor_mensal_brl ? fmtBRL(p.valor_mensal_brl) : '—';
        const vh = p.valor_hora_aula_brl ? fmtBRL(p.valor_hora_aula_brl) : '—';
        hpr += `<tr><td>${{p.instituicao}}</td><td>${{p.ano}}</td><td>${{p.regime}}</td><td>${{p.cargo}}</td><td>${{vm}}</td><td>${{vh}}</td><td>${{p.fonte}}</td></tr>`;
      }});
      hpr += '</tbody></table>';
      document.getElementById('tabPriv').innerHTML = hpr;

      // Tempo até Titular
      let ht = '<table><thead><tr><th>Período</th><th>Norma</th><th>Ingresso (Doutor)</th><th>Promoção a Titular</th><th>Tempo até Titular</th><th>Detalhamento</th></tr></thead><tbody>';
      DATA.prog_titular.forEach(p => {{
        const tempo = p.promocao_para_titular ? `${{p.tempo_minimo_anos}} anos` : `${{p.tempo_minimo_anos}} anos (teto ${{p.tempo_teto_carreira_anos}} + 2 anos concurso)`;
        ht += `<tr><td>${{p.periodo}}</td><td>${{p.norma}}</td><td>${{p.ingresso_doutor}}</td><td>${{p.promocao_para_titular ? 'Sim' : 'Não (concurso)'}}</td><td>${{tempo}}</td><td>${{p.detalhes}}</td></tr>`;
      }});
      ht += '</tbody></table>';
      document.getElementById('tabTit').innerHTML = ht;

      // Auxílio
      let h2 = '<table><thead><tr><th>Vigência</th><th>Valor Mensal</th><th>Unificado Nacionalmente</th><th>Norma</th></tr></thead><tbody>';
      DATA.aux_marcos.forEach(a => {{
        h2 += `<tr><td>${{a.vigencia}}</td><td>${{fmtBRL(a.valor)}}</td><td>${{a.unificado ? 'Sim' : 'Regional/Ref.'}}</td><td>${{a.norma}}</td></tr>`;
      }});
      h2 += '</tbody></table>';
      document.getElementById('tabAux').innerHTML = h2;

      // Bolsas
      let h3 = '<table><thead><tr><th>Vigência</th><th>Iniciação Científica</th><th>Mestrado</th><th>Doutorado</th><th>Pós-Doutorado</th><th>Norma</th></tr></thead><tbody>';
      DATA.bolsas_marcos.forEach(b => {{
        h3 += `<tr><td>${{b.vigencia}}</td><td>${{fmtBRL(b.ic)}}</td><td>${{fmtBRL(b.mestrado)}}</td><td>${{fmtBRL(b.doutorado)}}</td><td>${{fmtBRL(b.posdoc)}}</td><td>${{b.norma}}</td></tr>`;
      }});
      h3 += '</tbody></table>';
      document.getElementById('tabBol').innerHTML = h3;
    }}

    function update() {{
      const perfil = document.getElementById('perfilSelect').value;
      const ini = document.getElementById('mesInicio').value;
      const fim = document.getElementById('mesFim').value;
      const incAux = document.getElementById('incluirAux').checked;

      const rows = DATA.serie.filter(r => r.mes >= ini && r.mes <= fim);
      if (rows.length < 2) return;

      const r0 = rows[0], r1 = rows[rows.length - 1];
      const kReal = incAux ? 'real_com_aux' : 'real_sem_aux';
      const kNom = incAux ? 'bruto_com_aux' : 'bruto_sem_aux';
      const kSM = incAux ? 'sm_com_aux' : 'sm_sem_aux';

      const varReal = (r1[perfil][kReal] / r0[perfil][kReal] - 1) * 100;
      const varNom = (r1[perfil][kNom] / r0[perfil][kNom] - 1) * 100;
      const ipcaAcum = (r1.ipca_indice / r0.ipca_indice - 1) * 100;
      const varDoc = (r1.bolsa_doutorado_real / r0.bolsa_doutorado_real - 1) * 100;
      const varAux = (r1.auxilio_alimentacao_real / r0.auxilio_alimentacao_real - 1) * 100;

      document.getElementById('kpis').innerHTML = `
        <div class="kpi">
          <div class="label">Remuneração Real (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(r1[perfil][kReal])}}</div>
          <div class="delta ${{varReal >= 0 ? 'pos' : 'neg'}}">${{fmtPct(varReal)}} vs ${{r0.mes}} (${{fmtBRL(r0[perfil][kReal])}})</div>
        </div>
        <div class="kpi">
          <div class="label">Remuneração Nominal (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(r1[perfil][kNom])}}</div>
          <div class="delta">${{fmtPct(varNom)}} nom. • IPCA: ${{fmtPct(ipcaAcum)}}</div>
        </div>
        <div class="kpi">
          <div class="label">Salários Mínimos</div>
          <div class="value">${{r1[perfil][kSM].toFixed(2)}} SM</div>
          <div class="delta ${{r1[perfil][kSM] >= r0[perfil][kSM] ? 'pos' : 'neg'}}">Em ${{r0.mes}}: ${{r0[perfil][kSM].toFixed(2)}} SM</div>
        </div>
        <div class="kpi">
          <div class="label">Auxílio-Alimentação (${{r1.mes}})</div>
          <div class="value">${{fmtBRL(r1.auxilio_alimentacao)}}</div>
          <div class="delta ${{varAux >= 0 ? 'pos' : 'neg'}}">${{fmtPct(varAux)}} real • ${{(r1.auxilio_alimentacao / r1[perfil].bruto_com_aux * 100).toFixed(1)}}% do total</div>
        </div>
        <div class="kpi">
          <div class="label">Bolsa Doutorado Real</div>
          <div class="value">${{fmtBRL(r1.bolsa_doutorado_real)}}</div>
          <div class="delta ${{varDoc >= 0 ? 'pos' : 'neg'}}">${{fmtPct(varDoc)}} vs ${{r0.mes}} (${{fmtBRL(r0.bolsa_doutorado_real)}})</div>
        </div>
        <div class="kpi">
          <div class="label">Tempo Mín. até Titular</div>
          <div class="value">19 anos</div>
          <div class="delta pos">Desde 2013 (até 2012: só via concurso)</div>
        </div>
      `;

      const labels = rows.map(r => r.mes);
      destroyCharts();

      const commonOpts = {{
        responsive: true, maintainAspectRatio: false,
        interaction: {{ mode: 'index', intersect: false }},
        plugins: {{ legend: {{ labels: {{ color: '#cbd5e1', boxWidth: 12 }} }} }},
        scales: {{
          x: {{ ticks: {{ color: '#94a3b8', maxTicksLimit: 12 }}, grid: {{ color: '#1e293b' }} }},
          y: {{ ticks: {{ color: '#94a3b8' }}, grid: {{ color: '#334155' }} }}
        }}
      }};

      charts.realNom = new Chart(document.getElementById('chartRealNominal'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'Real (R$ Nov/2026)', data: rows.map(r => r[perfil][kReal]), borderColor: '#38bdf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Nominal (R$ correntes)', data: rows.map(r => r[perfil][kNom]), borderColor: '#fbbf24', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: commonOpts
      }});

      charts.comp = new Chart(document.getElementById('chartComposicao'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'Vencimento Básico', data: rows.map(r => r[perfil].vb), borderColor: '#38bdf8', backgroundColor: 'rgba(56,189,248,0.25)', fill: true, pointRadius: 0 }},
            {{ label: 'GAE / GED / GEMAS', data: rows.map(r => r[perfil].grat), borderColor: '#a78bfa', backgroundColor: 'rgba(167,139,250,0.25)', fill: true, pointRadius: 0 }},
            {{ label: 'RT / Adic. Titulação', data: rows.map(r => r[perfil].rt), borderColor: '#34d399', backgroundColor: 'rgba(52,211,153,0.25)', fill: true, pointRadius: 0 }},
            {{ label: 'Auxílio-Alimentação', data: rows.map(r => incAux ? r.auxilio_alimentacao : 0), borderColor: '#fbbf24', backgroundColor: 'rgba(251,191,36,0.25)', fill: true, pointRadius: 0 }}
          ]
        }},
        options: {{ ...commonOpts, scales: {{ ...commonOpts.scales, y: {{ ...commonOpts.scales.y, stacked: true }} }} }}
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
        options: commonOpts
      }});

      charts.sm = new Chart(document.getElementById('chartSM'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'Docente em Salários Mínimos', data: rows.map(r => r[perfil][kSM]), borderColor: '#38bdf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Razão Bolsa Doutorado / Docente (%)', data: rows.map(r => +(r.bolsa_doutorado / r[perfil][kNom] * 100).toFixed(2)), borderColor: '#fb7185', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: commonOpts
      }});

      charts.titular = new Chart(document.getElementById('chartTitular'), {{
        type: 'bar',
        data: {{
          labels: DATA.prog_titular.map(p => p.periodo),
          datasets: [
            {{
              label: 'Teto por Progressão na Carreira (anos)',
              data: DATA.prog_titular.map(p => p.tempo_teto_carreira_anos),
              backgroundColor: '#38bdf8'
            }},
            {{
              label: 'Tempo até Titular (anos, incl. +2 anos p/ concurso quando aplicável)',
              data: DATA.prog_titular.map(p => p.tempo_minimo_anos),
              backgroundColor: '#34d399'
            }}
          ]
        }},
        options: commonOpts
      }});

      const rowsSP = DATA.serie.filter(r => r.paulistas_rdidp !== null);
      charts.paulistas = new Chart(document.getElementById('chartPaulistas'), {{
        type: 'line',
        data: {{
          labels: rowsSP.map(r => r.mes),
          datasets: [
            {{ label: 'Federal Titular DE (Real)', data: rowsSP.map(r => r.titular_doutor.real_sem_aux), borderColor: '#38bdf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'USP/CRUESP MS-6 Titular (Real)', data: rowsSP.map(r => r.paulistas_rdidp.ms6_real), borderColor: '#a78bfa', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Federal Iniciante Doutor DE (Real)', data: rowsSP.map(r => r.iniciante_doutor.real_sem_aux), borderColor: '#fbbf24', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'USP/CRUESP MS-3.1 Doutor I (Real)', data: rowsSP.map(r => r.paulistas_rdidp.ms3_1_real), borderColor: '#34d399', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: commonOpts
      }});

      const pKey = (perfil === 'iniciante_grad') ? 'iniciante_doutor' : perfil;
      const rowsPrev = rows.filter(r => r.mes >= '2013-02');
      charts.previdencia = new Chart(document.getElementById('chartPrevidencia'), {{
        type: 'line',
        data: {{
          labels: rowsPrev.map(r => r.mes),
          datasets: [
            {{ label: 'RPPS Sem Teto (Pré-2013 / EC 103)', data: rowsPrev.map(r => r.previdencia[pKey].rpps_sem_teto), borderColor: '#fb7185', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'RPPS + Funpresp 8,5% (Desconto Servidor)', data: rowsPrev.map(r => r.previdencia[pKey].total_desconto_rpc), borderColor: '#38bdf8', borderWidth: 2, pointRadius: 0 }},
            {{ label: 'Adicional Patronal União (+8,5% Funpresp)', data: rowsPrev.map(r => r.previdencia[pKey].funpresp_uniao_patronal), borderColor: '#34d399', borderWidth: 2, pointRadius: 0 }}
          ]
        }},
        options: commonOpts
      }});

      const ult = DATA.serie[DATA.serie.length - 1];
      const labelsCar = ['Docente Inic. Doutor DE', 'USP MS-3.1', 'USP MS-6 Titular', 'Docente Titular DE', 'Auditor RFB (Inic.)', 'Juiz Fed. Subst.', 'Juiz Tit. / Procurador', 'Teto STF / Parl.'];
      const valsCar = [
        ult.iniciante_doutor.bruto_sem_aux,
        ult.paulistas_rdidp.ms3_1,
        ult.paulistas_rdidp.ms6,
        ult.titular_doutor.bruto_sem_aux,
        27283.25,
        37765.55,
        39753.21,
        46366.19
      ];
      charts.carreiras = new Chart(document.getElementById('chartCarreiras'), {{
        type: 'bar',
        data: {{
          labels: labelsCar,
          datasets: [{{ label: 'Remuneração Bruta Base 2026 (R$)', data: valsCar, backgroundColor: ['#fbbf24', '#34d399', '#a78bfa', '#38bdf8', '#fb7185', '#f472b6', '#818cf8', '#f87171'] }}]
        }},
        options: {{ ...commonOpts, indexAxis: 'y' }}
      }});
    }}

    ['perfilSelect', 'mesInicio', 'mesFim', 'incluirAux'].forEach(id => {{
      document.getElementById(id).addEventListener('change', update);
    }});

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
    print(f"Dashboard gerado com sucesso: {out} ({out.stat().st_size // 1024} KB) e {out_root}")


if __name__ == "__main__":
    main()
