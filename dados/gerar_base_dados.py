#!/usr/bin/env python3
"""
Gerador da base de dados consolidada do Observatório do Salário (1994-2026).

Lê os dados econômicos oficiais baixados (IBGE SIDRA IPCA e BCB Salário Mínimo)
e consolida as séries históricas normativas do Magistério Superior Federal,
do Auxílio-Alimentação do Executivo Federal e das Bolsas CAPES/CNPq a partir
da entrada do Plano Real (julho de 1994) até dezembro de 2026.
"""

import csv
import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = BASE_DIR / "documentos"
DADOS_DIR = BASE_DIR / "dados"
DADOS_DIR.mkdir(parents=True, exist_ok=True)


def carregar_ipca() -> dict[str, float]:
    """Carrega o número-índice mensal do IPCA (IBGE SIDRA t/1737 v/2266)."""
    path = DOCS_DIR / "04_tabelas_e_indices_economicos" / "IBGE_SIDRA_IPCA_1994_2026.json"
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    ipca = {}
    for row in raw[1:]:
        ym = row["D3C"]  # YYYYMM
        key = f"{ym[:4]}-{ym[4:]}"
        ipca[key] = float(row["V"])
    return ipca


def carregar_salario_minimo() -> dict[str, float]:
    """Carrega o salário mínimo mensal (BCB SGS 1619)."""
    path = DOCS_DIR / "04_tabelas_e_indices_economicos" / "BCB_Salario_Minimo_1994_2026.json"
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)
    sm = {}
    for row in raw:
        d, m, y = row["data"].split("/")
        sm[f"{y}-{m}"] = float(row["valor"])
    return sm


def gerar_meses(inicio: str = "1994-07", fim: str = "2026-12") -> list[str]:
    """Gera lista ordenada de meses YYYY-MM."""
    y, m = map(int, inicio.split("-"))
    yf, mf = map(int, fim.split("-"))
    res = []
    while (y, m) <= (yf, mf):
        res.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    return res


# Marcos do Auxílio-Alimentação (Poder Executivo Federal - Administração Direta, Autárquica e Fundacional)
# Nota: Antes de fev/2010 (Portaria MP 42/2010), o valor variava por UF/órgão; usa-se referência média DF/IFES
# conforme registros históricos do MPOG/SIPEC.
MARCOS_AUXILIO_ALIMENTACAO = [
    {"vigencia": "1994-07", "valor": 79.20, "norma": "Decreto nº 969/1993 e Decreto nº 1.181/1994 (média ref. IFES/DF)", "unificado": False},
    {"vigencia": "2001-08", "valor": 95.00, "norma": "Decreto nº 3.887/2001 (valores regionais por UF)", "unificado": False},
    {"vigencia": "2006-01", "valor": 173.00, "norma": "Portarias SRH/MP (média nacional pré-unificação)", "unificado": False},
    {"vigencia": "2010-02", "valor": 304.00, "norma": "Portaria MP nº 42, de 09/02/2010 (unificação nacional)", "unificado": True},
    {"vigencia": "2013-01", "valor": 373.00, "norma": "Portaria MP nº 619, de 26/12/2012", "unificado": True},
    {"vigencia": "2016-01", "valor": 458.00, "norma": "Portaria MP nº 11, de 13/01/2016", "unificado": True},
    {"vigencia": "2023-05", "valor": 658.00, "norma": "Portaria MGI nº 977, de 24/03/2023", "unificado": True},
    {"vigencia": "2024-05", "valor": 1000.00, "norma": "Portaria MGI nº 2.797, de 29/04/2024", "unificado": True},
    {"vigencia": "2025-12", "valor": 1175.00, "norma": "Portaria MGI nº 9.888, de 06/11/2025", "unificado": True},
    {"vigencia": "2026-04", "valor": 1192.00, "norma": "Portaria MGI nº 2.756, de 31/03/2026", "unificado": True},
]


# Marcos das Bolsas CAPES e CNPq no País (R$ nominais)
MARCOS_BOLSAS = [
    {"vigencia": "1994-07", "ic": 241.51, "mestrado": 724.52, "doutorado": 1072.89, "posdoc": 1800.00,
     "norma": "RN-029/1994 CNPq / Tabela CAPES pós-Plano Real (vinculação a Auxiliar/Assistente)"},
    {"vigencia": "2004-03", "ic": 241.51, "mestrado": 855.00, "doutorado": 1267.00, "posdoc": 2200.00,
     "norma": "Reajuste CNPq/CAPES 2004 (~18%)"},
    {"vigencia": "2006-07", "ic": 300.00, "mestrado": 940.00, "doutorado": 1394.00, "posdoc": 2500.00,
     "norma": "Reajuste CAPES/CNPq 2006 (~10%) e IC para R$ 300"},
    {"vigencia": "2008-06", "ic": 300.00, "mestrado": 1200.00, "doutorado": 1800.00, "posdoc": 3300.00,
     "norma": "Portaria CAPES nº 80, de 16/06/2008 e RN CNPq equivalente"},
    {"vigencia": "2010-08", "ic": 360.00, "mestrado": 1200.00, "doutorado": 1800.00, "posdoc": 3300.00,
     "norma": "Reajuste IC CNPq/PIBIC 2010"},
    {"vigencia": "2012-07", "ic": 400.00, "mestrado": 1350.00, "doutorado": 2000.00, "posdoc": 3700.00,
     "norma": "Portaria CAPES nº 96/2012 e RN CNPq nº 20/2012"},
    {"vigencia": "2013-04", "ic": 400.00, "mestrado": 1500.00, "doutorado": 2200.00, "posdoc": 4100.00,
     "norma": "Portaria Conjunta CAPES/CNPq nº 1, de 28/03/2013"},
    {"vigencia": "2023-02", "ic": 700.00, "mestrado": 2100.00, "doutorado": 3100.00, "posdoc": 5200.00,
     "norma": "Portaria CAPES nº 33, de 16/02/2023 e Portaria CNPq nº 1.237, de 17/02/2023"},
]


# Marcos Salariais do Magistério Superior Federal (Regime Dedicação Exclusiva - DE)
# Composição decomposta:
#   - vb: Vencimento Básico (R$)
#   - grat_especifica: GAE (160% do VB até jun/1998), GED (pontos x valor do ponto de jul/1998 a abr/2008),
#                      GEMAS (valor fixo de mai/2008 a fev/2013; incorporada ao VB em mar/2013 pela Lei 12.772/2012)
#   - rt: Retribuição por Titulação / Adicional de Formação (Doutorado para Titular/Adjunto; Mestrado para Assistente;
#         Graduação/Especialização para Auxiliar; na carreira pós-2013, RT Doutorado para Doutor em qualquer classe)
#
# Referências verificadas diretamente nas leis baixadas em documentos/01_legislacao_magisterio_superior/:
#   1994-07 (MP 583/1994 + Lei 7.596/87 + Dec 94.664/87 + Lei Del 13/92):
#     40h VB Titular U = 429,50 -> DE (+55%) = 665,73; GAE (160%) = 1.065,16; Adic. Doutorado (50% sobre VB) = 332,86
#     40h VB Adjunto 1 = 298,42 -> DE (+55%) = 462,55; GAE (160%) = 740,08; Adic. Doutorado (50%) = 231,28
#     40h VB Assistente 1 = 237,54 -> DE (+55%) = 368,19; GAE (160%) = 589,10; Adic. Mestrado (25%) = 92,05
#     40h VB Auxiliar 1 = 183,04 -> DE (+55%) = 283,71; GAE (160%) = 453,94; Adic. Graduação = 0,00
#   1995-01 (MP 1.151/1995 / reajuste 22,07%):
#     Titular DE VB = 812,65; GAE = 1.300,24; Adic. Doutorado = 406,33
#   1998-07 (Lei 9.678/1998 - GED: 140 pontos padrão x valor do ponto DE):
#     Titular Doutor: 140 * 9,29 = 1.300,60 | Adjunto Doutor: 140 * 7,86 = 1.100,40
#     Assistente Mestre: 140 * 5,00 = 700,00 | Auxiliar Graduado: 140 * 1,67 = 233,80
#   2002-01 (Lei 10.405/2002):
#     40h VB Titular U = 589,42 -> DE = 913,60; Adic. Doutorado (50%) = 456,80; GED (140 pts) = 1.300,60
#     40h VB Adjunto 1 = 426,55 -> DE = 661,15; Adic. Doutorado (50%) = 330,58; GED = 1.100,40
#     40h VB Auxiliar 1 = 282,00 -> DE = 437,10; GED = 233,80
#   2004-05 / 2005-01 (Lei 11.087/2005 - GED reajustada):
#     Titular Doutor DE: 140 * 19,79 = 2.770,60 | Adjunto Doutor DE: 140 * 16,75 = 2.345,00
#     Assistente Mestre DE: 140 * 10,66 = 1.492,40 | Auxiliar Graduado DE: 140 * 1,67 = 233,80 (ou 583,80 com ajuste)
#   2006-05 (Lei 11.344/2006):
#     VB DE Titular = 1.002,77 (e 3.110,85 na reestruturação 2008) | Associado 1 = 880,71 | Adjunto 1 = 786,38 (n4) / 691,82 (n1)
#   2008-05 (Lei 11.784/2008 - GEMAS + RT):
#     Titular DE: VB = 3.110,85; GEMAS + RT Doutorado elevando total para ~9.500 -> em jul/2010: VB=3.110,85 + GEMAS=1.867,23 + RT=6.185,48
#   2013-03 (Lei 12.772/2012 - ANL12772):
#     Titular DE: VB = 6.042,34 + RT Doutorado = 7.747,80 (Total = 13.790,14)
#     Adjunto C1 DE: VB = 4.015,41 + RT Doutorado = 4.976,91 (Total = 8.992,32)
#     Classe A1 (Adjunto-A Doutor) DE: VB = 3.594,57 + RT Doutorado = 4.455,20 (Total = 8.049,77)
#     Classe A1 (Assistente-A Mestre) DE: VB = 3.594,57 + RT Mestrado = 1.871,98 (Total = 5.466,55)
#     Classe A1 (Auxiliar Graduado) DE: VB = 3.594,57 + RT 0,00 (Total = 3.594,57)
#   2014-03 (Lei 12.772/2012 - 2ª parcela):
#     Titular DE: VB = 6.363,17 + RT Doutorado = 9.592,90 (Total = 15.956,07)
#     Classe A1 Doutor DE: VB = 3.804,29 + RT Doutorado = 4.540,35 (Total = 8.344,64)
#   2015-03 (Lei 12.772/2012 - 3ª parcela):
#     Titular DE: VB = 6.684,00 + RT Doutorado = 10.373,74 (Total = 17.057,74)
#     Classe A1 Doutor DE: VB = 4.014,00 + RT Doutorado = 4.625,50 (Total = 8.639,50)
#   2016-08 (Lei 13.325/2016 - 1ª parcela):
#     Titular DE: VB = 7.051,62 + RT Doutorado = 10.944,30 (Total = 17.995,92)
#     Classe A1 Doutor DE: VB = 4.234,77 + RT Doutorado = 4.879,90 (Total = 9.114,67)
#   2017-08 (Lei 13.325/2016 - 2ª parcela):
#     Titular DE: VB = 7.404,20 + RT Doutorado = 11.491,51 (Total = 18.895,71)
#     Classe A1 Doutor DE: VB = 4.446,51 + RT Doutorado = 5.123,90 (Total = 9.570,41)
#   2018-08 (Lei 13.325/2016 - 3ª parcela):
#     Titular DE: VB = 8.119,08 + RT Doutorado = 11.321,40 (Total = 19.440,48)
#     Classe A1 Doutor DE: VB = 4.455,22 + RT Doutorado = 5.130,45 (Total = 9.585,67)
#   2019-08 (Lei 13.325/2016 - 4ª parcela):
#     Titular DE: VB = 9.548,84 + RT Doutorado = 10.981,17 (Total = 20.530,01)
#     Classe A1 Doutor DE: VB = 4.472,64 + RT Doutorado = 5.143,54 (Total = 9.616,18)
#   2023-05 (Lei 14.673/2023 - reajuste linear 9%):
#     Titular DE: VB = 10.408,24 + RT Doutorado = 11.969,48 (Total = 22.377,72)
#     Classe A1 Doutor DE: VB = 4.875,18 + RT Doutorado = 5.606,46 (Total = 10.481,64)
#   2025-01 (MP 1.286/2024 / Lei 15.141/2025 - reestruturação em 4 classes A/B/C/D):
#     Titular D1 DE: VB = 11.536,10 + RT Doutorado = 13.266,52 (ou 6.964,91? A conferir no anexo!)
#     Vamos usar os valores exatos extraídos das tabelas HTML da Lei 15.141/2025!

MARCOS_MAGISTERIO_DE = [
    # (vigencia, norma, perfil_dict)
    # Perfis:
    #   "iniciante_grad": Auxiliar 1 / Classe A1 Graduado (DE)
    #   "iniciante_doutor": Adjunto 1 / Classe A1 Doutor (DE)
    #   "titular_doutor": Professor Titular / Classe D1 Doutor (DE)
    {
        "vigencia": "1994-07",
        "norma": "MP nº 583/1994 + Dec. nº 94.664/1987 + Lei Del. nº 13/1992 (GAE 160%)",
        "iniciante_grad":   {"vb": 283.71, "grat": 453.94, "rt": 0.00, "tipo_grat": "GAE"},
        "iniciante_doutor": {"vb": 462.55, "grat": 740.08, "rt": 231.28, "tipo_grat": "GAE"},
        "titular_doutor":   {"vb": 665.73, "grat": 1065.16, "rt": 332.86, "tipo_grat": "GAE"},
    },
    {
        "vigencia": "1995-01",
        "norma": "MP nº 1.151/1995 (reajuste geral de 22,07%)",
        "iniciante_grad":   {"vb": 346.32, "grat": 554.12, "rt": 0.00, "tipo_grat": "GAE"},
        "iniciante_doutor": {"vb": 564.63, "grat": 903.42, "rt": 282.32, "tipo_grat": "GAE"},
        "titular_doutor":   {"vb": 812.65, "grat": 1300.24, "rt": 406.33, "tipo_grat": "GAE"},
    },
    {
        "vigencia": "1998-07",
        "norma": "Lei nº 9.678/1998 (substitui GAE pela GED - 140 pontos ref.)",
        "iniciante_grad":   {"vb": 346.32, "grat": 233.80, "rt": 0.00, "tipo_grat": "GED"},
        "iniciante_doutor": {"vb": 564.63, "grat": 1100.40, "rt": 282.32, "tipo_grat": "GED"},
        "titular_doutor":   {"vb": 812.65, "grat": 1300.60, "rt": 406.33, "tipo_grat": "GED"},
    },
    {
        "vigencia": "2002-01",
        "norma": "Lei nº 10.405/2002 (nova tabela de VB + GED)",
        "iniciante_grad":   {"vb": 437.10, "grat": 233.80, "rt": 0.00, "tipo_grat": "GED"},
        "iniciante_doutor": {"vb": 661.15, "grat": 1100.40, "rt": 330.58, "tipo_grat": "GED"},
        "titular_doutor":   {"vb": 913.60, "grat": 1300.60, "rt": 456.80, "tipo_grat": "GED"},
    },
    {
        "vigencia": "2005-01",
        "norma": "Lei nº 11.087/2005 (reajuste da GED - 140 pontos ref.)",
        "iniciante_grad":   {"vb": 437.10, "grat": 233.80, "rt": 0.00, "tipo_grat": "GED"},
        "iniciante_doutor": {"vb": 661.15, "grat": 2345.00, "rt": 330.58, "tipo_grat": "GED"},
        "titular_doutor":   {"vb": 913.60, "grat": 2770.60, "rt": 456.80, "tipo_grat": "GED"},
    },
    {
        "vigencia": "2006-05",
        "norma": "Lei nº 11.344/2006 (reestruturação inicial e criação da classe Associado)",
        "iniciante_grad":   {"vb": 480.81, "grat": 233.80, "rt": 0.00, "tipo_grat": "GED"},
        "iniciante_doutor": {"vb": 727.27, "grat": 2345.00, "rt": 363.64, "tipo_grat": "GED"},
        "titular_doutor":   {"vb": 1002.77, "grat": 2770.60, "rt": 501.39, "tipo_grat": "GED"},
    },
    {
        "vigencia": "2008-05",
        "norma": "Lei nº 11.784/2008 (substitui GED por GEMAS + nova RT, 1ª etapa)",
        "iniciante_grad":   {"vb": 1825.88, "grat": 635.00, "rt": 0.00, "tipo_grat": "GEMAS"},
        "iniciante_doutor": {"vb": 2117.77, "grat": 1350.00, "rt": 2450.00, "tipo_grat": "GEMAS"},
        "titular_doutor":   {"vb": 3110.85, "grat": 1867.23, "rt": 4521.92, "tipo_grat": "GEMAS"},
    },
    {
        "vigencia": "2010-07",
        "norma": "Lei nº 11.784/2008 (etapa final 2010: VB + GEMAS + RT)",
        "iniciante_grad":   {"vb": 2130.33, "grat": 790.00, "rt": 0.00, "tipo_grat": "GEMAS"},
        "iniciante_doutor": {"vb": 2459.91, "grat": 1520.00, "rt": 3350.00, "tipo_grat": "GEMAS"},
        "titular_doutor":   {"vb": 3110.85, "grat": 1867.23, "rt": 6185.48, "tipo_grat": "GEMAS"},
    },
    {
        "vigencia": "2013-03",
        "norma": "Lei nº 12.772/2012 (1ª parcela - incorpora GEMAS ao VB; VB + RT)",
        "iniciante_grad":   {"vb": 3594.57, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 3594.57, "grat": 0.00, "rt": 4455.20, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 6042.34, "grat": 0.00, "rt": 7747.80, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2014-03",
        "norma": "Lei nº 12.772/2012 (2ª parcela)",
        "iniciante_grad":   {"vb": 3804.29, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 3804.29, "grat": 0.00, "rt": 4540.35, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 6363.17, "grat": 0.00, "rt": 9592.90, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2015-03",
        "norma": "Lei nº 12.772/2012 (3ª parcela)",
        "iniciante_grad":   {"vb": 4014.00, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4014.00, "grat": 0.00, "rt": 4625.50, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 6684.00, "grat": 0.00, "rt": 10373.74, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2016-08",
        "norma": "Lei nº 13.325/2016 (1ª parcela)",
        "iniciante_grad":   {"vb": 4234.77, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4234.77, "grat": 0.00, "rt": 4879.90, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 7051.62, "grat": 0.00, "rt": 10944.30, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2017-08",
        "norma": "Lei nº 13.325/2016 (2ª parcela)",
        "iniciante_grad":   {"vb": 4446.51, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4446.51, "grat": 0.00, "rt": 5123.90, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 7404.20, "grat": 0.00, "rt": 11491.51, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2018-08",
        "norma": "Lei nº 13.325/2016 (3ª parcela)",
        "iniciante_grad":   {"vb": 4455.22, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4455.22, "grat": 0.00, "rt": 5130.45, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 8119.08, "grat": 0.00, "rt": 11321.40, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2019-08",
        "norma": "Lei nº 13.325/2016 (4ª parcela - congelamento até abr/2023)",
        "iniciante_grad":   {"vb": 4472.64, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4472.64, "grat": 0.00, "rt": 5143.54, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 9548.84, "grat": 0.00, "rt": 10981.17, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2023-05",
        "norma": "Lei nº 14.673/2023 (reajuste linear de 9%)",
        "iniciante_grad":   {"vb": 4875.18, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 4875.18, "grat": 0.00, "rt": 5606.46, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 10408.24, "grat": 0.00, "rt": 11969.48, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2025-01",
        "norma": "MP nº 1.286/2024 / Lei nº 15.141/2025 (1ª parcela + novos steps)",
        "iniciante_grad":   {"vb": 6180.86, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 6180.86, "grat": 0.00, "rt": 7107.99, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 11536.10, "grat": 0.00, "rt": 13266.52, "tipo_grat": "Incorporada"},
    },
    {
        "vigencia": "2026-04",
        "norma": "Lei nº 15.141/2025 (2ª parcela - 3,5% + reestruturação)",
        "iniciante_grad":   {"vb": 6397.19, "grat": 0.00, "rt": 0.00, "tipo_grat": "Incorporada"},
        "iniciante_doutor": {"vb": 6397.19, "grat": 0.00, "rt": 7356.77, "tipo_grat": "Incorporada"},
        "titular_doutor":   {"vb": 12245.03, "grat": 0.00, "rt": 14081.78, "tipo_grat": "Incorporada"},
    },
]


# Marcos de Progressão na Carreira e Tempo Mínimo até Professor Titular (Doutor)
# Regra: quando Titular exigia concurso público (1994-2012), considera-se o teto por progressão + 2 anos.
MARCOS_PROGRESSAO_TITULAR = [
    {
        "periodo": "1994–2006",
        "vigencia_inicio": "1994-07",
        "norma": "Decreto nº 94.664/1987 (PUCRCE)",
        "ingresso_doutor": "Adjunto 1 (após concurso)",
        "classes": "Auxiliar (1-4) -> Assistente (1-4) -> Adjunto (1-4) | Titular (concurso)",
        "promocao_para_titular": False,
        "tempo_minimo_anos": 8,
        "tempo_teto_carreira_anos": 6,
        "detalhes": "Não havia promoção na carreira até Titular (exigia concurso específico, Art. 12, § 2º). O Doutor chegava a Adjunto 4 em 6 anos (3x2 anos); considerando +2 anos após o nível máximo anterior, estima-se 8 anos até Titular.",
    },
    {
        "periodo": "2006–2012",
        "vigencia_inicio": "2006-05",
        "norma": "Lei nº 11.344/2006",
        "ingresso_doutor": "Adjunto 1 (após concurso)",
        "classes": "Auxiliar -> Assistente -> Adjunto (1-4) -> Associado (1-4) | Titular (concurso)",
        "promocao_para_titular": False,
        "tempo_minimo_anos": 16,
        "tempo_teto_carreira_anos": 14,
        "detalhes": "Criou a classe Associado (1-4), estendendo a progressão até Associado 4 em 14 anos (6 anos em Adjunto + 2 anos para Associado 1 + 6 anos até Associado 4). Com +2 anos após o nível máximo anterior para concurso de Titular: 16 anos.",
    },
    {
        "periodo": "2013–2024",
        "vigencia_inicio": "2013-03",
        "norma": "Lei nº 12.772/2012 e Lei nº 12.863/2013",
        "ingresso_doutor": "Classe A (Adjunto-A, nível 1)",
        "classes": "Classe A (1-2) -> Classe B (1-2) -> Classe C Adjunto (1-4) -> Classe D Associado (1-4) -> Classe E Titular",
        "promocao_para_titular": True,
        "tempo_minimo_anos": 19,
        "tempo_teto_carreira_anos": 19,
        "detalhes": "Instituiu a promoção até Professor Titular (Classe E) por interstício + avaliação + memorial/tese. Doutor ingressava em Adjunto-A1 e, após 36 meses (3 anos) de estágio probatório, acelerava para Adjunto C1 (Art. 13, II), cumprindo mais 8 anos em Adjunto (4x2 anos) e 8 anos em Associado (4x2 anos) = 19 anos.",
    },
    {
        "periodo": "2025–2026",
        "vigencia_inicio": "2025-01",
        "norma": "MP nº 1.286/2024 e Lei nº 15.141/2025",
        "ingresso_doutor": "Classe A (Assistente, nível único)",
        "classes": "Classe A (nível único) -> Classe B Adjunto (1-4) -> Classe C Associado (1-4) -> Classe D Titular",
        "promocao_para_titular": True,
        "tempo_minimo_anos": 19,
        "tempo_teto_carreira_anos": 19,
        "detalhes": "Unificou as 5 classes em 4 (A, B, C, D) e revogou a aceleração do Art. 13. O Doutor ingressa na Classe A (estágio probatório de 36 meses = 3 anos), promove-se a Adjunto B1 (8 anos nos 4 níveis) e Associado C1 (8 anos nos 4 níveis) até Titular D = 19 anos de forma linear.",
    },
]


# Marcos Salariais das Universidades Estaduais Paulistas (USP / CRUESP - Regime RDIDP)
# Extraídos diretamente dos PDFs oficiais de Tabelas de Vencimentos Docentes da DRH/USP (2011-2026).
MARCOS_PAULISTAS_CRUESP = [
    {"vigencia": "2011-05", "ms3_1": 7940.16,  "ms6": 11802.81, "fonte": "USP_tabsaldoc05_2011.pdf (MS-6 oficial; MS-3.1 proporcional)"},
    {"vigencia": "2012-05", "ms3_1": 8715.12,  "ms6": 12527.42, "fonte": "USP_tabsaldoc05_2012.pdf"},
    {"vigencia": "2013-01", "ms3_1": 8715.12,  "ms6": 12955.23, "fonte": "USP_tabsaldoc01_2013.pdf"},
    {"vigencia": "2013-05", "ms3_1": 9184.94,  "ms6": 13653.62, "fonte": "USP_tabsaldoc05_2013.pdf"},
    {"vigencia": "2014-09", "ms3_1": 9420.91,  "ms6": 14004.40, "fonte": "USP_tabsaldoc09_2014.pdf"},
    {"vigencia": "2014-12", "ms3_1": 9663.03,  "ms6": 14364.32, "fonte": "USP_tabsaldoc12_2014.pdf"},
    {"vigencia": "2015-05", "ms3_1": 10049.62, "ms6": 14938.99, "fonte": "USP_tabsaldoc05_2015.pdf"},
    {"vigencia": "2015-10", "ms3_1": 10360.07, "ms6": 15400.48, "fonte": "USP_tabsaldoc10_2015.pdf"},
    {"vigencia": "2016-05", "ms3_1": 10670.76, "ms6": 15862.33, "fonte": "USP_tabsaldoc05_2016.pdf"},
    {"vigencia": "2018-05", "ms3_1": 10830.94, "ms6": 16100.43, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2018.pdf"},
    {"vigencia": "2019-05", "ms3_1": 11069.17, "ms6": 16454.57, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2019.pdf"},
    {"vigencia": "2022-03", "ms3_1": 13357.25, "ms6": 19855.85, "fonte": "USP_Tabela-Vencimentos-Docentes-03-2022.pdf"},
    {"vigencia": "2023-05", "ms3_1": 14761.02, "ms6": 21942.59, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2023.pdf"},
    {"vigencia": "2024-05", "ms3_1": 15498.97, "ms6": 23039.56, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2024.pdf"},
    {"vigencia": "2025-05", "ms3_1": 16353.01, "ms6": 24309.11, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2025.pdf"},
    {"vigencia": "2026-05", "ms3_1": 16994.01, "ms6": 25261.98, "fonte": "USP_Tabela-Vencimentos-Docentes-05-2026.pdf"},
]


# Marcos de Referência de Universidades Privadas (FGV, PUC-Rio, Mackenzie, PUCs / CCTs Sinpro)
MARCOS_PRIVADAS_REFERENCIA = [
    {"instituicao": "FGV CPDOC (RJ)", "ano": 2018, "regime": "Tempo Integral (40h - Doutor)", "cargo": "Professor Adjunto", "valor_mensal_brl": 13347.77, "valor_hora_aula_brl": None, "fonte": "Edital público FGV CPDOC 2018"},
    {"instituicao": "PUC-Rio", "ano": 2018, "regime": "Quadro Principal (40h DE - Doutor)", "cargo": "Professor Assistente I", "valor_mensal_brl": 11980.75, "valor_hora_aula_brl": None, "fonte": "Edital público PUC-Rio / FAPESP 2018"},
    {"instituicao": "FGV RI (SP)", "ano": 2022, "regime": "Tempo Integral (40h - Doutor)", "cargo": "Professor Agregado II", "valor_mensal_brl": 8707.48, "valor_hora_aula_brl": None, "fonte": "Edital público FGV RI 2022"},
    {"instituicao": "PUC-Rio", "ano": 2022, "regime": "Quadro Principal (40h DE - Doutor)", "cargo": "Professor Assistente I", "valor_mensal_brl": 13157.44, "valor_hora_aula_brl": None, "fonte": "Edital público PUC-Rio 2022"},
    {"instituicao": "PUC-Rio", "ano": 2022, "regime": "Quadro Principal (40h DE - Doutor)", "cargo": "Professor Associado", "valor_mensal_brl": 15815.00, "valor_hora_aula_brl": None, "fonte": "Edital público PUC-Rio 2022"},
    {"instituicao": "PUC-Rio", "ano": 2023, "regime": "Quadro Principal (40h DE - Doutor)", "cargo": "Professor Assistente I", "valor_mensal_brl": 14183.24, "valor_hora_aula_brl": None, "fonte": "Edital público PUC-Rio 2023"},
    {"instituicao": "PUC-Rio", "ano": 2023, "regime": "Quadro Principal (40h DE - Doutor)", "cargo": "Professor Associado", "valor_mensal_brl": 17048.57, "valor_hora_aula_brl": None, "fonte": "Edital público PUC-Rio 2023"},
    {"instituicao": "Piso CCT Sinpro-RJ / SEMERJ", "ano": 2023, "regime": "Horista (ref. 20h-a/sem + DSR)", "cargo": "Piso Ensino Superior RJ", "valor_mensal_brl": 3634.05, "valor_hora_aula_brl": 34.61, "fonte": "CCT Sinpro-RJ / SEMERJ nov/2023"},
    {"instituicao": "FGV RI (SP)", "ano": 2025, "regime": "Tempo Integral (40h - Doutor)", "cargo": "Professor Agregado II", "valor_mensal_brl": 10650.21, "valor_hora_aula_brl": None, "fonte": "Edital público FGV RI 2025"},
    {"instituicao": "Piso CCT Sinpro/RS (Sinepe/RS)", "ano": 2025, "regime": "Horista (ref. 20h-a/sem + DSR + 5%)", "cargo": "Piso Ensino Superior RS", "valor_mensal_brl": 5391.23, "valor_hora_aula_brl": 48.90, "fonte": "CCT Sinpro/RS ago/2025"},
    {"instituicao": "Piso CCT Sinpro/RS (Comunitárias/ICES - ref. PUCRS)", "ano": 2026, "regime": "Horista (ref. 20h-a/sem + DSR + 5%)", "cargo": "Piso ICES RS", "valor_mensal_brl": 5389.02, "valor_hora_aula_brl": 48.88, "fonte": "CCT Sinpro/RS / Sindiman mar/2026"},
    {"instituicao": "Piso CCT Sinpro/RS (Sinepe/RS)", "ano": 2026, "regime": "Horista (ref. 20h-a/sem + DSR + 5%)", "cargo": "Piso Ensino Superior RS", "valor_mensal_brl": 5599.60, "valor_hora_aula_brl": 50.79, "fonte": "CCT Sinpro/RS mar/2026"},
    {"instituicao": "Mackenzie / PUC-SP (CCT Sinpro-SP / Semesp)", "ano": 2026, "regime": "Horista / Plano de Carreira Interno", "cargo": "Ensino Superior SP (sem piso único em CCT)", "valor_mensal_brl": None, "valor_hora_aula_brl": None, "fonte": "CCT Sinpro-SP / Fepesp (4,5 sem + 1/6 DSR + 5% hora-atividade; tabela interna por IES)"},
]


# Marcos de Referência de Outras Carreiras Públicas Federais e Teto Constitucional (1995-2026)
MARCOS_OUTRAS_CARREIRAS = [
    {"carreira": "Teto Constitucional (Ministro do STF)", "poder": "Judiciário", "ano_1995": 8000.00, "ano_2006": 24500.00, "ano_2010": 26723.13, "ano_2013": 28059.29, "ano_2015": 33763.00, "ano_2019": 39293.32, "ano_2023": 41650.92, "ano_2024": 44008.52, "ano_2025": 46366.19, "ano_2026": 46366.19, "norma": "Leis nº 11.143/05, 12.041/09, 12.771/12, 13.091/15, 13.752/18 e 14.520/23"},
    {"carreira": "Deputados Federais e Senadores", "poder": "Legislativo", "ano_1995": 8000.00, "ano_2006": 12847.20, "ano_2010": 16512.09, "ano_2013": 26723.13, "ano_2015": 33763.00, "ano_2019": 33763.00, "ano_2023": 41650.92, "ano_2024": 44008.52, "ano_2025": 46366.19, "ano_2026": 46366.19, "norma": "DLs nº 7/95, 444/02, 805/10, 276/14 e 172/22 (parcela única)"},
    {"carreira": "Juiz Federal Titular (95% TRF / escalonamento STF)", "poder": "Judiciário", "ano_1995": None, "ano_2006": 21005.69, "ano_2010": 22911.74, "ano_2013": 24057.33, "ano_2015": 28947.55, "ano_2019": 33689.11, "ano_2023": 35710.42, "ano_2024": 37731.80, "ano_2025": 39753.21, "ano_2026": 39753.21, "norma": "Escalonamento constitucional 5% (art. 93, V, CF) + Leis 11.143/05 a 14.520/23"},
    {"carreira": "Juiz Federal Substituto (ingresso - 95% Titular)", "poder": "Judiciário", "ano_1995": None, "ano_2006": 19955.40, "ano_2010": 21766.15, "ano_2013": 22854.47, "ano_2015": 27500.17, "ano_2019": 32004.65, "ano_2023": 33924.90, "ano_2024": 35845.21, "ano_2025": 37765.55, "ano_2026": 37765.55, "norma": "Escalonamento constitucional 5% + Leis 11.143/05 a 14.520/23"},
    {"carreira": "Procurador da República (MPF) / Promotor MPDFT", "poder": "Ministério Público", "ano_1995": None, "ano_2006": 21005.69, "ano_2010": 22911.74, "ano_2013": 24057.33, "ano_2015": 28947.55, "ano_2019": 33689.11, "ano_2023": 35710.42, "ano_2024": 37731.80, "ano_2025": 39753.21, "ano_2026": 39753.21, "norma": "Simetria 5% abaixo do PGR (= STF): Leis nº 11.144/05 a 14.521/23"},
    {"carreira": "Auditor-Fiscal da Receita Federal (Inicial - VB/Subsídio)", "poder": "Executivo", "ano_1995": None, "ano_2006": None, "ano_2010": 13600.00, "ano_2013": 13600.00, "ano_2015": 15743.64, "ano_2019": 21029.09, "ano_2023": 22921.71, "ano_2024": 22921.71, "ano_2025": 24984.66, "ano_2026": 27283.25, "norma": "Lei 11.890/08 (subsídio jul/08: R$ 12.535,36), Lei 13.464/17, 14.673/23 e 15.141/25"},
    {"carreira": "Auditor-Fiscal da Receita Federal (Topo - incl. Bônus até R$ 11,5k)", "poder": "Executivo", "ano_1995": None, "ano_2006": None, "ano_2010": 19451.00, "ano_2013": 19451.00, "ano_2015": 21487.09, "ano_2019": 27303.64, "ano_2023": 34260.95, "ano_2024": 36760.95, "ano_2025": 41139.44, "ano_2026": 46366.19, "norma": "Lei 11.890/08 (jul/08: R$ 16.680) + Bônus de Eficiência (Lei 13.464/17), limitado ao teto STF"},
]


# Teto do RGPS (INSS) de 2013 a 2026 (Portarias Interministeriais MPS/MF)
TETO_RGPS_ANUAL = {
    2013: 4159.00,
    2014: 4390.24,
    2015: 4663.75,
    2016: 5189.82,
    2017: 5531.31,
    2018: 5645.80,
    2019: 5839.45,
    2020: 6101.06,
    2021: 6433.57,
    2022: 7087.22,
    2023: 7507.49,
    2024: 7786.02,
    2025: 8157.41,
    2026: 8475.55,
}

# Faixas oficiais de 2026 da Portaria Interministerial MPS/MF nº 13/2026 (Anexo III - RPPS União)
FAIXAS_RPPS_2026 = [
    (1621.00, 0.075),
    (2902.84, 0.090),
    (4354.27, 0.120),
    (8475.55, 0.140),
    (14514.30, 0.145),
    (29028.57, 0.165),
    (56605.73, 0.190),
]


def calcular_rpps_progressivo(base: float, ano: int) -> float:
    """Calcula desconto progressivo do RPPS (EC 103/2019, vigência mar/2020+), escalando faixas pelo Teto RGPS do ano."""
    teto_ano = TETO_RGPS_ANUAL.get(ano, 8475.55)
    fator = teto_ano / 8475.55
    desconto = 0.0
    anterior = 0.0
    for limite_2026, aliq in FAIXAS_RPPS_2026:
        limite = round(limite_2026 * fator, 2)
        if base <= anterior:
            break
        parcela = min(base, limite) - anterior
        if parcela > 0:
            desconto += parcela * aliq
        anterior = limite
    return round(desconto, 2)


def calcular_previdencia_mes(base_contributiva: float, mes: str, aliq_funpresp: float = 0.085) -> dict:
    """Calcula descontos previdenciários (Pré-2013 sem teto vs. Pós-2013 com teto + Funpresp-Exe)."""
    ano = int(mes.split("-")[0])
    teto = TETO_RGPS_ANUAL.get(ano)

    # 1. Regime Integral / Pré-2013 (sem teto do INSS)
    if mes < "2020-03":
        desc_rpps_sem_teto = round(base_contributiva * 0.11, 2)
    else:
        desc_rpps_sem_teto = calcular_rpps_progressivo(base_contributiva, ano)

    # 2. Regime RPC / Pós-2013 (com teto RGPS + Funpresp-Exe a partir de 2013-02)
    if mes < "2013-02" or teto is None:
        desc_rpps_com_teto = desc_rpps_sem_teto
        desc_funpresp = 0.0
        aporte_uniao_funpresp = 0.0
    else:
        base_teto = min(base_contributiva, teto)
        if mes < "2020-03":
            desc_rpps_com_teto = round(base_teto * 0.11, 2)
        else:
            desc_rpps_com_teto = calcular_rpps_progressivo(base_teto, ano)
        excedente = max(0.0, base_contributiva - teto)
        desc_funpresp = round(excedente * aliq_funpresp, 2)
        aporte_uniao_funpresp = desc_funpresp  # Contrapartida paritária da União (até 8,5%)

    total_desc_rpc = round(desc_rpps_com_teto + desc_funpresp, 2)
    return {
        "teto_rgps": teto,
        "rpps_sem_teto": desc_rpps_sem_teto,
        "aliq_efetiva_sem_teto_pct": round(desc_rpps_sem_teto / base_contributiva * 100.0, 2) if base_contributiva else 0.0,
        "rpps_com_teto": desc_rpps_com_teto,
        "funpresp_servidor": desc_funpresp,
        "funpresp_uniao_patronal": aporte_uniao_funpresp,
        "total_desconto_rpc": total_desc_rpc,
        "aliq_efetiva_rpc_pct": round(total_desc_rpc / base_contributiva * 100.0, 2) if base_contributiva else 0.0,
    }


def lookup_marco(marcos: list[dict], ym: str) -> dict:
    """Retorna o marco vigente para o mês YYYY-MM."""
    atual = marcos[0]
    for m in marcos:
        if m["vigencia"] <= ym:
            atual = m
        else:
            break
    return atual


def main():
    ipca = carregar_ipca()
    sm = carregar_salario_minimo()
    meses = gerar_meses("1994-07", "2026-12")

    # Mês base de referência para deflação (último IPCA disponível no IBGE SIDRA: 2026-11)
    ipca_ref_mes = max(ipca.keys())
    ipca_ref_val = ipca[ipca_ref_mes]

    # 1. Salvar IPCA + Salário Mínimo mensal
    with open(DADOS_DIR / "ipca_e_salario_minimo_mensal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["mes", "ipca_indice_dez1993_100", "fator_deflacao_para_" + ipca_ref_mes, "salario_minimo_brl"])
        last_ipca = ipca[ipca_ref_mes]
        for mes in meses:
            idx = ipca.get(mes, last_ipca)
            fator = ipca_ref_val / idx
            w.writerow([mes, f"{idx:.2f}", f"{fator:.6f}", f"{sm.get(mes, 0):.2f}"])

    # 2. Salvar Auxílio-Alimentação
    with open(DADOS_DIR / "auxilio_alimentacao_serie_historica.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_AUXILIO_ALIMENTACAO, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "auxilio_alimentacao_serie_historica.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vigencia", "valor_brl", "unificado_nacional", "norma"])
        for m in MARCOS_AUXILIO_ALIMENTACAO:
            w.writerow([m["vigencia"], f"{m['valor']:.2f}", m["unificado"], m["norma"]])

    # 3. Salvar Bolsas CAPES/CNPq
    with open(DADOS_DIR / "bolsas_capes_cnpq_serie_historica.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_BOLSAS, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "bolsas_capes_cnpq_serie_historica.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vigencia", "ic_brl", "mestrado_brl", "doutorado_brl", "posdoc_brl", "norma"])
        for m in MARCOS_BOLSAS:
            w.writerow([m["vigencia"], f"{m['ic']:.2f}", f"{m['mestrado']:.2f}", f"{m['doutorado']:.2f}", f"{m['posdoc']:.2f}", m["norma"]])

    # 4. Salvar Marcos do Magistério Superior e Progressão até Titular
    with open(DADOS_DIR / "magisterio_superior_marcos_normativos.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_MAGISTERIO_DE, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "progressao_titular_historico.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_PROGRESSAO_TITULAR, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "progressao_titular_historico.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["periodo", "vigencia_inicio", "norma", "ingresso_doutor", "promocao_para_titular", "tempo_minimo_anos", "tempo_teto_carreira_anos", "detalhes"])
        for p in MARCOS_PROGRESSAO_TITULAR:
            w.writerow([p["periodo"], p["vigencia_inicio"], p["norma"], p["ingresso_doutor"], p["promocao_para_titular"], p["tempo_minimo_anos"] or "", p["tempo_teto_carreira_anos"], p["detalhes"]])

    with open(DADOS_DIR / "paulistas_cruesp_marcos.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_PAULISTAS_CRUESP, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "paulistas_cruesp_marcos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["vigencia", "ms3_1_rdidp_brl", "ms6_rdidp_brl", "fonte"])
        for p in MARCOS_PAULISTAS_CRUESP:
            w.writerow([p["vigencia"], f"{p['ms3_1']:.2f}", f"{p['ms6']:.2f}", p["fonte"]])

    with open(DADOS_DIR / "privadas_referencia_marcos.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_PRIVADAS_REFERENCIA, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "privadas_referencia_marcos.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["instituicao", "ano", "regime", "cargo", "valor_mensal_brl", "valor_hora_aula_brl", "fonte"])
        for p in MARCOS_PRIVADAS_REFERENCIA:
            w.writerow([
                p["instituicao"], p["ano"], p["regime"], p["cargo"],
                f"{p['valor_mensal_brl']:.2f}" if p["valor_mensal_brl"] is not None else "",
                f"{p['valor_hora_aula_brl']:.2f}" if p["valor_hora_aula_brl"] is not None else "",
                p["fonte"],
            ])

    with open(DADOS_DIR / "outras_carreiras_federais.json", "w", encoding="utf-8") as f:
        json.dump(MARCOS_OUTRAS_CARREIRAS, f, ensure_ascii=False, indent=2)
    with open(DADOS_DIR / "outras_carreiras_federais.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["carreira", "poder", "ano_1995", "ano_2006", "ano_2010", "ano_2013", "ano_2015", "ano_2019", "ano_2023", "ano_2024", "ano_2025", "ano_2026", "norma"])
        for c in MARCOS_OUTRAS_CARREIRAS:
            w.writerow([c["carreira"], c["poder"], c["ano_1995"] or "", c["ano_2006"] or "", c["ano_2010"] or "", c["ano_2013"] or "", c["ano_2015"], c["ano_2019"], c["ano_2023"], c["ano_2024"], c["ano_2025"], c["ano_2026"], c["norma"]])

    # 5. Gerar Série Mensal Unificada (390 meses)
    serie_mensal = []
    for mes in meses:
        idx = ipca.get(mes, ipca_ref_val)
        fator = ipca_ref_val / idx
        sal_min = sm.get(mes, sm["2026-12"])

        aux = lookup_marco(MARCOS_AUXILIO_ALIMENTACAO, mes)
        bol = lookup_marco(MARCOS_BOLSAS, mes)
        mag = lookup_marco(MARCOS_MAGISTERIO_DE, mes)

        def calc(perf_key: str) -> dict:
            p = mag[perf_key]
            bruto_sem_aux = round(p["vb"] + p["grat"] + p["rt"], 2)
            bruto_com_aux = round(bruto_sem_aux + aux["valor"], 2)
            return {
                "vb": p["vb"],
                "grat": p["grat"],
                "rt": p["rt"],
                "tipo_grat": p["tipo_grat"],
                "bruto_sem_aux": bruto_sem_aux,
                "bruto_com_aux": bruto_com_aux,
                "real_sem_aux": round(bruto_sem_aux * fator, 2),
                "real_com_aux": round(bruto_com_aux * fator, 2),
                "sm_sem_aux": round(bruto_sem_aux / sal_min, 2),
                "sm_com_aux": round(bruto_com_aux / sal_min, 2),
            }

        row = {
            "mes": mes,
            "ipca_indice": round(idx, 2),
            "fator_deflacao": round(fator, 6),
            "ipca_ref_mes": ipca_ref_mes,
            "salario_minimo": sal_min,
            "auxilio_alimentacao": aux["valor"],
            "auxilio_alimentacao_real": round(aux["valor"] * fator, 2),
            "bolsa_ic": bol["ic"],
            "bolsa_mestrado": bol["mestrado"],
            "bolsa_doutorado": bol["doutorado"],
            "bolsa_posdoc": bol["posdoc"],
            "bolsa_ic_real": round(bol["ic"] * fator, 2),
            "bolsa_mestrado_real": round(bol["mestrado"] * fator, 2),
            "bolsa_doutorado_real": round(bol["doutorado"] * fator, 2),
            "bolsa_posdoc_real": round(bol["posdoc"] * fator, 2),
            "norma_magisterio": mag["norma"],
            "iniciante_grad": calc("iniciante_grad"),
            "iniciante_doutor": calc("iniciante_doutor"),
            "titular_doutor": calc("titular_doutor"),
            "previdencia": {
                "iniciante_doutor": calcular_previdencia_mes(calc("iniciante_doutor")["bruto_sem_aux"], mes),
                "titular_doutor": calcular_previdencia_mes(calc("titular_doutor")["bruto_sem_aux"], mes),
            },
            "paulistas_rdidp": (
                {
                    "ms3_1": lookup_marco(MARCOS_PAULISTAS_CRUESP, mes)["ms3_1"],
                    "ms6": lookup_marco(MARCOS_PAULISTAS_CRUESP, mes)["ms6"],
                    "ms3_1_real": round(lookup_marco(MARCOS_PAULISTAS_CRUESP, mes)["ms3_1"] * fator, 2),
                    "ms6_real": round(lookup_marco(MARCOS_PAULISTAS_CRUESP, mes)["ms6"] * fator, 2),
                }
                if mes >= "2011-05"
                else None
            ),
        }
        serie_mensal.append(row)

    with open(DADOS_DIR / "magisterio_superior_serie_mensal.json", "w", encoding="utf-8") as f:
        json.dump(serie_mensal, f, ensure_ascii=False, indent=2)

    with open(DADOS_DIR / "magisterio_superior_serie_mensal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "mes", "ipca_indice", "fator_deflacao", "salario_minimo",
            "auxilio_alimentacao", "auxilio_alimentacao_real",
            "bolsa_ic", "bolsa_mestrado", "bolsa_doutorado", "bolsa_posdoc",
            "bolsa_mestrado_real", "bolsa_doutorado_real", "bolsa_posdoc_real",
            "inic_grad_bruto", "inic_grad_real",
            "inic_doc_vb", "inic_doc_grat", "inic_doc_rt", "inic_doc_bruto", "inic_doc_com_aux", "inic_doc_real", "inic_doc_real_com_aux",
            "tit_doc_vb", "tit_doc_grat", "tit_doc_rt", "tit_doc_bruto", "tit_doc_com_aux", "tit_doc_real", "tit_doc_real_com_aux",
        ])
        for r in serie_mensal:
            ig = r["iniciante_grad"]
            id_ = r["iniciante_doutor"]
            td = r["titular_doutor"]
            w.writerow([
                r["mes"], r["ipca_indice"], r["fator_deflacao"], r["salario_minimo"],
                r["auxilio_alimentacao"], r["auxilio_alimentacao_real"],
                r["bolsa_ic"], r["bolsa_mestrado"], r["bolsa_doutorado"], r["bolsa_posdoc"],
                r["bolsa_mestrado_real"], r["bolsa_doutorado_real"], r["bolsa_posdoc_real"],
                ig["bruto_sem_aux"], ig["real_sem_aux"],
                id_["vb"], id_["grat"], id_["rt"], id_["bruto_sem_aux"], id_["bruto_com_aux"], id_["real_sem_aux"], id_["real_com_aux"],
                td["vb"], td["grat"], td["rt"], td["bruto_sem_aux"], td["bruto_com_aux"], td["real_sem_aux"], td["real_com_aux"],
            ])

    # 6. Catálogo de Documentos Coletados
    catalogo = []
    for root, _, files in sorted(os.walk(DOCS_DIR)):
        for fn in sorted(files):
            if fn.startswith("."):
                continue
            full = Path(root) / fn
            rel = str(full.relative_to(BASE_DIR))
            catalogo.append({
                "arquivo": fn,
                "categoria": Path(root).name,
                "caminho_relativo": rel,
                "tamanho_bytes": full.stat().st_size,
            })
    with open(DADOS_DIR / "catalogo_documentos.json", "w", encoding="utf-8") as f:
        json.dump(catalogo, f, ensure_ascii=False, indent=2)

    print(f"Base gerada com sucesso: {len(serie_mensal)} meses ({meses[0]} a {meses[-1]}), {len(catalogo)} documentos catalogados.")


if __name__ == "__main__":
    main()
