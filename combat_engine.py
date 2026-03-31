"""
Motor de dados do combate: dificuldade, inimigos, campanha e balanceamento.
"""
import copy
from pathlib import Path

from ataque import Ataque


DIFICULDADE = {
    "Facil": {
        "mult_pv_elarion": 1.25,
        "mult_pv_inimigo": 0.8,
        "bonus_ca_inimigo": -1,
        "mult_dano_inimigo": 0.85,
    },
    "Normal": {
        "mult_pv_elarion": 1.0,
        "mult_pv_inimigo": 1.0,
        "bonus_ca_inimigo": 0,
        "mult_dano_inimigo": 1.0,
    },
    "Dificil": {
        "mult_pv_elarion": 0.85,
        "mult_pv_inimigo": 1.2,
        "bonus_ca_inimigo": 1,
        "mult_dano_inimigo": 1.15,
    },
}

# Queimadura: 1 turno, dano 1d3 (mais leve)
QUEIMADURA_TURNOS = 1
QUEIMADURA_DADO = (1, 3)

CAMPANHA_ORDEM = ["Goblin", "Aranha", "Bugbear"]
RECUPERACAO_ENTRE_LUTAS = 0.5  # 50% do PV maximo perdido


def _arredondar_pv(valor):
    return max(1, int(round(valor)))


def criar_elarion(dificuldade="Normal"):
    cfg = DIFICULDADE.get(dificuldade, DIFICULDADE["Normal"])
    pv = _arredondar_pv(24 * cfg["mult_pv_elarion"])
    return {
        "nome": "Elarion",
        "PV": pv,
        "PV_max": pv,
        "CA": 14,
        "mod_iniciativa": 3,
        "imunidades": [],
        "fraquezas": [],
        "resistencias": [],
        "_escudo_valor": 0,
    }


def criar_ataques_elarion():
    return [
        Ataque("Raio de Fogo", "fogo", "1d20+6", "2d6+3", 0),
        Ataque("Raio Ardente", "fogo", "1d20+5", "2d6", 0, quantidade_ataques=3),
        Ataque("Lanca de Gelo", "frio", "1d20+5", "2d6+2", 0),
        Ataque("Escudo Arcano", "magico", "1d20+0", "1d6+2", 0, tipo_efeito="buff_escudo"),
        Ataque("Cura Menor", "magico", "1d20+0", "1d8+2", 0, tipo_efeito="cura"),
    ]


def criar_inimigo(nome_inimigo, dificuldade="Normal"):
    cfg = DIFICULDADE.get(dificuldade, DIFICULDADE["Normal"])

    inimigos = {
        "Goblin": {
            "ficha": {
                "nome": "Goblin",
                "PV": 30,
                "CA": 13,
                "mod_iniciativa": 2,
                "imunidades": [],
                "fraquezas": [],
                "resistencias": [],
                "_passiva": "evasivo",
            },
            "ataques": [
                Ataque("Adaga", "perfura", "1d20+4", "1d6+2", 0),
                Ataque("Flecha Curta", "perfura", "1d20+5", "1d8+1", 0),
                Ataque("Fintar e Golpear", "perfura", "1d20+3", "1d4+2", 0),
            ],
        },
        "Bugbear": {
            "ficha": {
                "nome": "Bugbear",
                "PV": 42,
                "CA": 14,
                "mod_iniciativa": 1,
                "imunidades": [],
                "fraquezas": [],
                "resistencias": [],
                "_passiva": "brutal",
                "_contador_brutal": 0,
            },
            "ataques": [
                Ataque("Maca Pesada", "contundente", "1d20+5", "2d8+2", 0),
                Ataque("Machadinha", "corte", "1d20+4", "1d10+2", 0),
            ],
        },
        "Aranha": {
            "ficha": {
                "nome": "Aranha",
                "PV": 34,
                "CA": 15,
                "mod_iniciativa": 3,
                "imunidades": [],
                "fraquezas": ["fogo"],
                "resistencias": [],
                "_passiva": "veneno",
            },
            "ataques": [
                Ataque("Mordida Venenosa", "veneno", "1d20+6", "2d6+1", 0),
                Ataque("Patas Cortantes", "corte", "1d20+5", "1d8+2", 0),
                Ataque("Teia", "contundente", "1d20+4", "1d6", 0),
            ],
        },
    }
    dados = inimigos[nome_inimigo]
    ficha = copy.deepcopy(dados["ficha"])
    ficha["PV"] = _arredondar_pv(ficha["PV"] * cfg["mult_pv_inimigo"])
    ficha["PV_max"] = ficha["PV"]
    ficha["CA"] = ficha["CA"] + cfg["bonus_ca_inimigo"]
    ficha["_ca_base"] = ficha["CA"]
    ataques = list(dados["ataques"])
    return ficha, ataques


def caminhos_retratos():
    base = Path(__file__).parent / "artes_cartas"
    return {
        "Elarion": base / "elarion.png",
        "Goblin": base / "goblin.png",
        "Bugbear": base / "bugbear.png",
        "Aranha": base / "aranha.png",
    }


def diagnosticar_assets():
    """Lista arquivos esperados e se existem (case-insensitive no Windows)."""
    resultados = []
    for nome, path in caminhos_retratos().items():
        ok = path.exists()
        if not ok and nome == "Aranha":
            alt = path.parent / "spider.png"
            if alt.exists():
                ok = True
                path = alt
        if not ok and nome == "Elarion":
            alt = path.parent / "Elarion.png"
            if alt.exists():
                ok = True
        resultados.append((nome, str(path), ok))
    return resultados
