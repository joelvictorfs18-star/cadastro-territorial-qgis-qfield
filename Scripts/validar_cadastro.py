"""Validação referencial da base fictícia; não altera o GeoPackage.

Executar: python Scripts/validar_cadastro.py
"""
from pathlib import Path
import sqlite3
import json
import sys

DB = Path(__file__).resolve().parents[1] / "cadastro_ficticio.gpkg"
RELACOES = [
    ("setores", "uuid_distrito", "distritos"),
    ("quadras", "uuid_setor", "setores"),
    ("lotes", "uuid_quadra", "quadras"),
    ("edificacoes", "uuid_lote", "lotes"),
    ("unidades", "uuid_lote", "lotes"),
    ("unidades", "uuid_edificacao", "edificacoes"),
    ("controle_campo", "uuid_lote", "lotes"),
]
CAMADAS = ["distritos", "setores", "quadras", "lotes", "edificacoes", "unidades", "controle_campo"]


def analisar(path=DB):
    resultados = {}
    problemas = {}
    with sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True) as con:
        resultados["integridade_sqlite"] = con.execute("PRAGMA integrity_check").fetchone()[0]
        resultados["registros"] = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in CAMADAS}
        for t in CAMADAS:
            problemas[f"{t}: uuid ausente"] = con.execute(f"SELECT count(*) FROM {t} WHERE uuid IS NULL OR trim(uuid)=''").fetchone()[0]
            problemas[f"{t}: uuid duplicado"] = con.execute(f"SELECT coalesce(sum(n-1),0) FROM (SELECT count(*) n FROM {t} WHERE uuid IS NOT NULL GROUP BY uuid HAVING n>1)").fetchone()[0]
        for child, fk, parent in RELACOES:
            match = f"SELECT count(*) FROM {child} c LEFT JOIN {parent} p ON c.{fk}=p.uuid WHERE p.uuid IS NULL"
            if fk == "uuid_edificacao":
                # Lotes baldios e áreas públicas podem ter unidade territorial sem edificação.
                match += f" AND NOT ((c.{fk} IS NULL OR trim(c.{fk})='') AND c.utilizacao IN ('Sem uso','Uso público'))"
            problemas[f"{child}.{fk}: vínculo ausente/inválido"] = con.execute(match).fetchone()[0]
        problemas["unidades: edificação de outro lote"] = con.execute("SELECT count(*) FROM unidades u JOIN edificacoes e ON u.uuid_edificacao=e.uuid WHERE u.uuid_lote<>e.uuid_lote").fetchone()[0]
        problemas["controle: lotes sem registro"] = con.execute("SELECT count(*) FROM lotes l LEFT JOIN controle_campo c ON l.uuid=c.uuid_lote WHERE c.uuid IS NULL").fetchone()[0]
        problemas["controle: lotes duplicados"] = con.execute("SELECT coalesce(sum(n-1),0) FROM (SELECT count(*) n FROM controle_campo GROUP BY uuid_lote HAVING n>1)").fetchone()[0]
        problemas["controle: visita sem data ou visita inválida"] = con.execute("SELECT count(*) FROM controle_campo WHERE visitas<0 OR (status<>'Pendente' AND (visitas<1 OR data_visita IS NULL))").fetchone()[0]
        resultados["controle_por_status"] = dict(con.execute("SELECT status,count(*) FROM controle_campo GROUP BY status"))
        resultados["unidades_territoriais_sem_edificacao"] = con.execute("SELECT count(*) FROM unidades WHERE uuid_edificacao IS NULL OR trim(uuid_edificacao)=''").fetchone()[0]
    resultados["verificacoes"] = problemas
    resultados["aprovado"] = resultados["integridade_sqlite"] == "ok" and not any(problemas.values())
    return resultados


if __name__ == "__main__":
    r = analisar()
    print(json.dumps(r, indent=2, ensure_ascii=False))
    sys.exit(0 if r["aprovado"] else 1)
