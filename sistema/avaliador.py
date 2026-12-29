#!/usr/bin/env python3
"""
Sistema de Avaliação da Evolução Salarial dos Docentes do Magistério Superior
Federal e das Bolsas CAPES/CNPq no Brasil (Plano Real 1994-2026).

Uso:
    python3 sistema/avaliador.py
    python3 sistema/avaliador.py --inicio 1994-07 --fim 2026-12 --perfil titular_doutor
"""

import argparse
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DADOS_DIR = BASE_DIR / "dados"


def carregar_serie() -> list[dict]:
    with open(DADOS_DIR / "magisterio_superior_serie_mensal.json", encoding="utf-8") as f:
        return json.load(f)


def carregar_progressao_titular() -> list[dict]:
    with open(DADOS_DIR / "progressao_titular_historico.json", encoding="utf-8") as f:
        return json.load(f)


def buscar_mes(serie: list[dict], mes: str) -> dict:
    for r in serie:
        if r["mes"] == mes:
            return r
    raise ValueError(f"Mês {mes} não encontrado na série (1994-07 a 2026-12).")


def fmt_brl(val: float) -> str:
    return f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def avaliar_evolucao(inicio: str = "1994-07", fim: str = "2026-12", perfil: str = "titular_doutor", incluir_aux: bool = True) -> dict:
    serie = carregar_serie()
    r0 = buscar_mes(serie, inicio)
    r1 = buscar_mes(serie, fim)

    recorte = [r for r in serie if inicio <= r["mes"] <= fim]
    chave_real = "real_com_aux" if incluir_aux else "real_sem_aux"
    chave_bruto = "bruto_com_aux" if incluir_aux else "bruto_sem_aux"

    p0 = r0[perfil]
    p1 = r1[perfil]
    inflacao_acum = (r1["ipca_indice"] / r0["ipca_indice"] - 1.0) * 100.0
    var_nominal = (p1[chave_bruto] / p0[chave_bruto] - 1.0) * 100.0
    var_real = (p1[chave_real] / p0[chave_real] - 1.0) * 100.0

    pico = max(recorte, key=lambda r: r[perfil][chave_real])
    vale = min(recorte, key=lambda r: r[perfil][chave_real])

    # Bolsas CAPES/CNPq
    bolsas_resumo = {}
    for mod in ["ic", "mestrado", "doutorado", "posdoc"]:
        b0_nom = r0[f"bolsa_{mod}"]
        b1_nom = r1[f"bolsa_{mod}"]
        b0_real = r0[f"bolsa_{mod}_real"]
        b1_real = r1[f"bolsa_{mod}_real"]
        bolsas_resumo[mod] = {
            "nominal_inicio": b0_nom,
            "nominal_fim": b1_nom,
            "real_inicio": b0_real,
            "real_fim": b1_real,
            "var_nominal_pct": round((b1_nom / b0_nom - 1.0) * 100.0, 2),
            "var_real_pct": round((b1_real / b0_real - 1.0) * 100.0, 2),
        }

    # Auxílio-Alimentação
    aux_var_real = (r1["auxilio_alimentacao_real"] / r0["auxilio_alimentacao_real"] - 1.0) * 100.0

    return {
        "periodo": {"inicio": inicio, "fim": fim, "ipca_ref": r1["ipca_ref_mes"]},
        "perfil": perfil,
        "incluir_auxilio_alimentacao": incluir_aux,
        "inflacao_ipca_acumulada_pct": round(inflacao_acum, 2),
        "salario_inicio_nominal": p0[chave_bruto],
        "salario_fim_nominal": p1[chave_bruto],
        "salario_inicio_real": p0[chave_real],
        "salario_fim_real": p1[chave_real],
        "variacao_nominal_pct": round(var_nominal, 2),
        "variacao_real_pct": round(var_real, 2),
        "sm_inicio": p0["sm_com_aux" if incluir_aux else "sm_sem_aux"],
        "sm_fim": p1["sm_com_aux" if incluir_aux else "sm_sem_aux"],
        "pico_real": {"mes": pico["mes"], "valor_real": pico[perfil][chave_real]},
        "vale_real": {"mes": vale["mes"], "valor_real": vale[perfil][chave_real]},
        "auxilio_alimentacao": {
            "inicio_nominal": r0["auxilio_alimentacao"],
            "fim_nominal": r1["auxilio_alimentacao"],
            "inicio_real": r0["auxilio_alimentacao_real"],
            "fim_real": r1["auxilio_alimentacao_real"],
            "var_real_pct": round(aux_var_real, 2),
            "peso_na_remuneracao_inicio_pct": round(r0["auxilio_alimentacao"] / r0[perfil]["bruto_com_aux"] * 100.0, 2),
            "peso_na_remuneracao_fim_pct": round(r1["auxilio_alimentacao"] / r1[perfil]["bruto_com_aux"] * 100.0, 2),
        },
        "bolsas_capes_cnpq": bolsas_resumo,
        "progressao_ate_titular": carregar_progressao_titular(),
    }


def imprimir_relatorio(res: dict) -> None:
    per = res["periodo"]
    print("=" * 78)
    print(f"AVALIAÇÃO DA EVOLUÇÃO SALARIAL - MAGISTÉRIO SUPERIOR FEDERAL & BOLSAS")
    print(f"Período: {per['inicio']} a {per['fim']} | Deflator: IPCA IBGE (base {per['ipca_ref']})")
    print(f"Perfil: {res['perfil']} | Auxílio-Alimentação incluído: {res['incluir_auxilio_alimentacao']}")
    print("=" * 78)
    print(f"Inflação IPCA acumulada no período: {res['inflacao_ipca_acumulada_pct']:+.2f}%")
    print(f"Remuneração Nominal: {fmt_brl(res['salario_inicio_nominal'])} -> {fmt_brl(res['salario_fim_nominal'])} ({res['variacao_nominal_pct']:+.2f}%)")
    print(f"Remuneração Real (base {per['ipca_ref']}): {fmt_brl(res['salario_inicio_real'])} -> {fmt_brl(res['salario_fim_real'])} ({res['variacao_real_pct']:+.2f}%)")
    print(f"Em Salários Mínimos: {res['sm_inicio']:.2f} SM -> {res['sm_fim']:.2f} SM")
    print(f"Pico Real no período: {res['pico_real']['mes']} ({fmt_brl(res['pico_real']['valor_real'])})")
    print(f"Vale Real no período: {res['vale_real']['mes']} ({fmt_brl(res['vale_real']['valor_real'])})")
    print("-" * 78)
    aux = res["auxilio_alimentacao"]
    print(f"Auxílio-Alimentação: {fmt_brl(aux['inicio_nominal'])} -> {fmt_brl(aux['fim_nominal'])} | Real: {fmt_brl(aux['inicio_real'])} -> {fmt_brl(aux['fim_real'])} ({aux['var_real_pct']:+.2f}%)")
    print(f"  Peso do Auxílio-Alimentação na remuneração total: {aux['peso_na_remuneracao_inicio_pct']:.2f}% -> {aux['peso_na_remuneracao_fim_pct']:.2f}%")
    print("-" * 78)
    print("BOLSAS CAPES/CNPq (Evolução Nominal e Real):")
    for mod, b in res["bolsas_capes_cnpq"].items():
        print(f"  {mod.upper():10s}: {fmt_brl(b['nominal_inicio'])} -> {fmt_brl(b['nominal_fim'])} ({b['var_nominal_pct']:+.1f}% nom.) | Real: {fmt_brl(b['real_inicio'])} -> {fmt_brl(b['real_fim'])} ({b['var_real_pct']:+.2f}%)")
    print("-" * 78)
    print("TRAJETÓRIA E TEMPO MÍNIMO ATÉ PROFESSOR TITULAR (DOUTOR):")
    for p in res.get("progressao_ate_titular", []):
        if p["promocao_para_titular"]:
            tempo = f"{p['tempo_minimo_anos']} anos (promoção na carreira)"
        else:
            tempo = f"{p['tempo_minimo_anos']} anos (teto {p['tempo_teto_carreira_anos']} anos + 2 anos p/ concurso de Titular)"
        print(f"  {p['periodo']} | {p['norma']} -> {tempo}")
    sp = [r for r in carregar_serie() if r.get("paulistas_rdidp") is not None]
    if sp:
        s0, s1 = sp[0], sp[-1]
        v_ms3 = (s1["paulistas_rdidp"]["ms3_1_real"] / s0["paulistas_rdidp"]["ms3_1_real"] - 1) * 100
        v_ms6 = (s1["paulistas_rdidp"]["ms6_real"] / s0["paulistas_rdidp"]["ms6_real"] - 1) * 100
        print("-" * 78)
        print(f"ESTADUAIS PAULISTAS (USP/CRUESP - RDIDP, {s0['mes']} a {s1['mes']}):")
        print(f"  MS-3.1 (Doutor I) : {fmt_brl(s0['paulistas_rdidp']['ms3_1'])} -> {fmt_brl(s1['paulistas_rdidp']['ms3_1'])} | Real: {fmt_brl(s0['paulistas_rdidp']['ms3_1_real'])} -> {fmt_brl(s1['paulistas_rdidp']['ms3_1_real'])} ({v_ms3:+.2f}%)")
        print(f"  MS-6   (Titular)  : {fmt_brl(s0['paulistas_rdidp']['ms6'])} -> {fmt_brl(s1['paulistas_rdidp']['ms6'])} | Real: {fmt_brl(s0['paulistas_rdidp']['ms6_real'])} -> {fmt_brl(s1['paulistas_rdidp']['ms6_real'])} ({v_ms6:+.2f}%)")
    serie = carregar_serie()
    ult = serie[-1]
    perf_prev = res["perfil"] if res["perfil"] in ("iniciante_doutor", "titular_doutor") else "titular_doutor"
    pv = ult["previdencia"][perf_prev]
    print("-" * 78)
    print(f"PREVIDÊNCIA FEDERAL EM {ult['mes']} ({perf_prev} | Base: {fmt_brl(ult[perf_prev]['bruto_sem_aux'])} | Teto RGPS: {fmt_brl(pv['teto_rgps'])}):")
    print(f"  Regime Pré-2013 (EC 103/19 sem teto): Desconto RPPS = {fmt_brl(pv['rpps_sem_teto'])} ({pv['aliq_efetiva_sem_teto_pct']:.2f}% efetivo)")
    print(f"  Regime Pós-2013 (RPPS até Teto + Funpresp-Exe 8,5%):")
    print(f"    RPPS (PSS) até Teto   : {fmt_brl(pv['rpps_com_teto'])}")
    print(f"    Funpresp-Exe Servidor : {fmt_brl(pv['funpresp_servidor'])}")
    print(f"    Total Descontado      : {fmt_brl(pv['total_desconto_rpc'])} ({pv['aliq_efetiva_rpc_pct']:.2f}% efetivo)")
    print(f"    Adicional Patronal União (+8,5%): +{fmt_brl(pv['funpresp_uniao_patronal'])} (poupança total Funpresp = {fmt_brl(pv['funpresp_servidor'] + pv['funpresp_uniao_patronal'])}/mês)")
    print("=" * 78)


def main():
    parser = argparse.ArgumentParser(description="Avaliador da Evolução Salarial do Magistério Superior e Bolsas CAPES/CNPq")
    parser.add_argument("--inicio", default="1994-07", help="Mês inicial YYYY-MM (padrão: 1994-07)")
    parser.add_argument("--fim", default="2026-12", help="Mês final YYYY-MM (padrão: 2026-12)")
    parser.add_argument("--perfil", default="titular_doutor", choices=["iniciante_grad", "iniciante_doutor", "titular_doutor"])
    parser.add_argument("--sem-auxilio", action="store_true", help="Excluir auxílio-alimentação do cálculo")
    parser.add_argument("--json", action="store_true", help="Imprimir saída em JSON")
    args = parser.parse_args()

    res = avaliar_evolucao(args.inicio, args.fim, args.perfil, incluir_aux=not args.sem_auxilio)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        imprimir_relatorio(res)


if __name__ == "__main__":
    main()
