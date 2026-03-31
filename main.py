from ataque import Ataque
from combate import Combate


def perguntar_sim_nao(pergunta):
    while True:
        resposta = input(f"{pergunta} (s/n): ").strip().lower()
        if resposta in ("s", "sim"):
            return True
        if resposta in ("n", "nao", "não"):
            return False
        print("Resposta invalida. Digite 's' ou 'n'.")


def criar_combatentes():
    mago = {
        "nome": "Elarion",
        "PV": 24,
        "CA": 14,
        "mod_iniciativa": 3,
        "imunidades": [],
        "fraquezas": [],
        "resistencias": []
    }

    goblin = {
        "nome": "Goblin",
        "PV": 30,
        "CA": 13,
        "mod_iniciativa": 2,
        "imunidades": [],
        "fraquezas": [],
        "resistencias": []
    }

    ataques_mago = [
        Ataque("Raio de Fogo", "fogo", "1d20+6", "2d6+3", 0),
        Ataque("Raio Ardente", "fogo", "1d20+5", "2d6", 0, quantidade_ataques=3),
    ]

    ataques_goblin = [
        Ataque("Adaga", "perfura", "1d20+4", "1d6+2", 0),
        Ataque("Flecha Curta", "perfura", "1d20+5", "1d8+1", 0),
    ]

    return mago, goblin, ataques_mago, ataques_goblin


if __name__ == "__main__":
    efeitos_sonoros = perguntar_sim_nao("Deseja ativar efeitos sonoros (beep)?")
    mago, goblin, ataques_mago, ataques_goblin = criar_combatentes()
    combate = Combate(
        mago,
        goblin,
        ataques_mago,
        ataques_goblin,
        combatentes_controlados_usuario=[mago["nome"]],
        efeitos_sonoros=efeitos_sonoros
    )
    combate.iniciar()
