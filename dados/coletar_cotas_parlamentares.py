#!/usr/bin/env python3
"""
Coleta e agrega os dados oficiais e auditáveis das cotas parlamentares:
- Câmara dos Deputados (CEAP): https://www.camara.leg.br/cotas/Ano-{ano}.csv.zip (2009-2026)
- Senado Federal (CEAPS): https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/despesas_ceaps/{ano} (2008-2026)

Calcula a média mensal anualizada (ponderada por parlamentar-mês ativo) para evitar
distorções de picos sazonais de final de ano ou meses com entregas parciais.
"""
import csv
import io
import json
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DADOS_DIR = BASE_DIR / "dados"
DOCS_DIR = BASE_DIR / "documentos" / "07_outras_carreiras_federais"


def fetch_senado_ceaps():
    resultados = {}
    for ano in range(2008, 2027):
        url = f"https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/despesas_ceaps/{ano}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            rows = json.loads(r.read())
        total_valor = 0.0
        senador_meses = set()
        meses_presentes = set()
        for row in rows:
            val = float(row.get("valorReembolsado") or 0.0)
            mes = row.get("mes")
            cod = row.get("codSenador")
            total_valor += val
            if mes and cod:
                senador_meses.add((cod, int(mes)))
                meses_presentes.add(int(mes))
        n_sm = len(senador_meses)
        media_mensal = round(total_valor / n_sm, 2) if n_sm > 0 else 0.0
        resultados[str(ano)] = {
            "ano": ano,
            "meses_cobertos": sorted(meses_presentes),
            "registros": len(rows),
            "parlamentar_meses": n_sm,
            "total_anual": round(total_valor, 2),
            "media_mensal_por_parlamentar": media_mensal,
        }
        print(f"Senado CEAPS {ano}: meses={len(meses_presentes)} parl_meses={n_sm} media=R$ {media_mensal:,.2f}")
    return resultados


def fetch_camara_ceap():
    resultados = {}
    for ano in range(2009, 2027):
        url = f"https://www.camara.leg.br/cotas/Ano-{ano}.csv.zip"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            zf = zipfile.ZipFile(io.BytesIO(r.read()))
        total_valor = 0.0
        dep_meses = set()
        meses_presentes = set()
        registros = 0
        with zf.open(zf.namelist()[0]) as f:
            text = io.TextIOWrapper(f, encoding="utf-8-sig", errors="replace")
            reader = csv.DictReader(text, delimiter=";")
            for row in reader:
                uf = (row.get("sgUF") or "").strip()
                ide = (row.get("ideCadastro") or "").strip()
                # Excluir gastos de lideranças partidárias (sem ideCadastro / sgUF == NA)
                if not ide or uf == "NA":
                    continue
                try:
                    doc = float((row.get("vlrDocumento") or "0").replace(",", "."))
                    glosa = float((row.get("vlrGlosa") or "0").replace(",", "."))
                    val = doc - glosa
                except ValueError:
                    continue
                mes_str = (row.get("numMes") or "").strip()
                if not mes_str.isdigit():
                    continue
                mes = int(mes_str)
                total_valor += val
                dep_meses.add((ide, mes))
                meses_presentes.add(mes)
                registros += 1
        n_dm = len(dep_meses)
        media_mensal = round(total_valor / n_dm, 2) if n_dm > 0 else 0.0
        resultados[str(ano)] = {
            "ano": ano,
            "meses_cobertos": sorted(meses_presentes),
            "registros": registros,
            "parlamentar_meses": n_dm,
            "total_anual": round(total_valor, 2),
            "media_mensal_por_parlamentar": media_mensal,
        }
        print(f"Camara CEAP  {ano}: meses={len(meses_presentes)} parl_meses={n_dm} media=R$ {media_mensal:,.2f}")
    return resultados


def main():
    out_dados = DADOS_DIR / "parlamentares_cotas_anual.json"
    if out_dados.exists():
        with open(out_dados, encoding="utf-8") as f:
            prev = json.load(f)
        senado = prev.get("senado_ceaps_anual") or fetch_senado_ceaps()
        print("Reutilizando CEAPS (Senado Federal) já coletado.")
    else:
        print("Coletando CEAPS (Senado Federal)...")
        senado = fetch_senado_ceaps()
    print("\nColetando CEAP (Câmara dos Deputados)...")
    camara = fetch_camara_ceap()

    saida = {
        "fonte_senado": "https://adm.senado.gov.br/adm-dadosabertos/api/v1/senadores/despesas_ceaps/{ano}",
        "fonte_camara": "https://www.camara.leg.br/cotas/Ano-{ano}.csv.zip",
        "senado_ceaps_anual": senado,
        "camara_ceap_anual": camara,
    }
    out_dados = DADOS_DIR / "parlamentares_cotas_anual.json"
    out_docs = DOCS_DIR / "DadosAbertos_Congresso_Cotas_2008_2026.json"
    with open(out_dados, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)
    with open(out_docs, "w", encoding="utf-8") as f:
        json.dump(saida, f, ensure_ascii=False, indent=2)
    print(f"\nSalvo em {out_dados} e {out_docs}")


if __name__ == "__main__":
    main()
