from dados import Dados
import time

class Ataque:
    def __init__(
        self,
        nome,
        tipo_dano,
        rolagem_ataque,
        rolagem_dano,
        modificador_ataque,
        quantidade_ataques=1,
        tipo_efeito="ataque"
    ):
        """
        Inicializa um ataque.
        :param nome: Nome do ataque (ex: "Raio de Fogo")
        :param tipo_dano: Tipo de dano (ex: "fogo", "corte", "mágico")
        :param rolagem_ataque: Expressão de rolagem para ataque (ex: "1d20+5")
        :param rolagem_dano: Expressão de rolagem para dano (ex: "2d6+3")
        :param modificador_ataque: Modificador adicional ao ataque
        """
        self.nome = nome
        self.tipo_dano = tipo_dano
        self.rolagem_ataque = rolagem_ataque
        self.rolagem_dano = rolagem_dano
        self.modificador_ataque = modificador_ataque
        self.quantidade_ataques = max(1, int(quantidade_ataques))
        self.tipo_efeito = tipo_efeito

    def rolar_dado(self, expressao):
        """
        Rola dados de acordo com a expressão dada (ex: "1d20+4").
        :param expressao: String no formato 'XdY+Z' (ex: "2d6+3").
        :return: O resultado da rolagem como dicionário {'total', 'rolagens', 'modificador'}.
        """
        dados = Dados()
        return dados.rolar(expressao)

    def _animar_rolagem(self, texto="Rolando", passos=3, atraso=0.2, log_fn=print):
        if log_fn is None:
            return
        print(f"{texto}", end="", flush=True)
        for _ in range(passos):
            time.sleep(atraso)
            print(".", end="", flush=True)
        print()

    def _beep(self, habilitado=False):
        if habilitado:
            print("\a", end="", flush=True)

    def executar(
        self,
        atacante,
        alvo,
        efeitos_sonoros=False,
        log_fn=print,
        animacao=True,
        mult_dano=1.0
    ):
        """
        Executa o ataque entre o atacante e o alvo.
        :param atacante: A ficha do personagem ou monstro que está atacando.
        :param alvo: A ficha do personagem ou monstro que está sendo atacado.
        :return: O resultado do ataque.
        """
        if self.tipo_efeito == "cura":
            if animacao:
                self._animar_rolagem("[Cura] Rolando cura")
            cura = self.rolar_dado(self.rolagem_dano)
            if log_fn:
                log_fn(f"[Cura] {cura['rolagens']} {cura['modificador']:+d} = {cura['total']}")
            pv_max = atacante.get("PV_max", atacante["PV"])
            antes = atacante["PV"]
            atacante["PV"] = min(atacante["PV"] + cura["total"], pv_max)
            ganho = atacante["PV"] - antes
            if log_fn:
                log_fn(f"[Cura] {atacante['nome']} recupera {ganho} PV.")
            return {
                "acertou": True,
                "dano": 0,
                "cura": ganho,
                "PV_restante": alvo["PV"],
                "ataque_total": 0,
                "dano_bruto": 0,
                "critico": False,
                "falha_critica": False,
                "eventos": [],
                "acertos": 0,
                "tipo_efeito": "cura",
            }

        if self.tipo_efeito == "buff_escudo":
            if animacao:
                self._animar_rolagem("[Escudo] Canalizando")
            esc = self.rolar_dado(self.rolagem_dano)
            if log_fn:
                log_fn(f"[Escudo] {esc['rolagens']} {esc['modificador']:+d} = {esc['total']}")
            atacante["_escudo_valor"] = atacante.get("_escudo_valor", 0) + esc["total"]
            if log_fn:
                log_fn(f"[Escudo] {atacante['nome']} ganha {esc['total']} pontos de absorcao.")
            return {
                "acertou": True,
                "dano": 0,
                "cura": 0,
                "escudo": esc["total"],
                "PV_restante": alvo["PV"],
                "ataque_total": 0,
                "dano_bruto": 0,
                "critico": False,
                "falha_critica": False,
                "eventos": [],
                "acertos": 0,
                "tipo_efeito": "buff_escudo",
            }

        eventos = []
        dano_total_ataque = 0
        acertos = 0

        for indice in range(1, self.quantidade_ataques + 1):
            if self.quantidade_ataques > 1 and log_fn:
                log_fn(f"[Sequencia] Disparo {indice}/{self.quantidade_ataques}")

            if animacao:
                self._animar_rolagem("[Dado] Rolando ataque")
            ataque = self.rolar_dado(self.rolagem_ataque)
            natural = ataque["rolagens"][0] if ataque["rolagens"] else None
            critico = natural == 20
            falha_critica = natural == 1
            tipo_rolagem = ataque['tipo_rolagem']
            if tipo_rolagem:
                brutas = ataque['detalhes'].get("rolagens_brutas", [])
                if log_fn:
                    log_fn(
                        f"[Dado] Rolagem de ataque ({tipo_rolagem}): {brutas} -> {ataque['rolagens'][0]} "
                        f"{ataque['modificador']:+d} = {ataque['total']}"
                    )
            else:
                if log_fn:
                    log_fn(
                        f"[Dado] Rolagem de ataque: {ataque['rolagens']} {ataque['modificador']:+d} = {ataque['total']}"
                    )

            if falha_critica:
                if log_fn:
                    log_fn("[Critico] Falha critica! Ataque erra automaticamente.")
                self._beep(efeitos_sonoros)
                eventos.append({"acertou": False, "dano": 0, "critico": False, "falha_critica": True, "ataque_total": ataque["total"]})
                continue

            if critico or ataque['total'] >= alvo['CA']:
                acertos += 1
                if critico and log_fn:
                    log_fn("[Critico] 20 natural! Acerto critico.")
                if log_fn:
                    log_fn(f"[Acerto] Ataque bem-sucedido! ({ataque['total']} vs CA {alvo['CA']})")
                if critico:
                    self._beep(efeitos_sonoros)

                if animacao:
                    self._animar_rolagem("[Dado] Rolando dano")
                dano = self.rolar_dado(self.rolagem_dano)
                if log_fn:
                    log_fn(f"[Dado] Dano: {dano['rolagens']} {dano['modificador']:+d} = {dano['total']}")

                dano_base = dano['total'] * 2 if critico else dano['total']
                if critico and log_fn:
                    log_fn(f"[Critico] Dano critico aplicado: {dano['total']} x2 = {dano_base}")

                dano_final = self.aplicar_resistencias(dano_base, alvo, log_fn=log_fn)
                dano_final = float(dano_final) * float(mult_dano)
                dano_final = int(round(dano_final))

                if alvo.get("_escudo_valor", 0) > 0 and dano_final > 0:
                    absorvido = min(dano_final, alvo["_escudo_valor"])
                    dano_final -= absorvido
                    alvo["_escudo_valor"] -= absorvido
                    if log_fn:
                        log_fn(
                            f"[Escudo] Absorve {absorvido}. Escudo restante: {alvo['_escudo_valor']}."
                        )

                alvo['PV'] -= dano_final
                dano_total_ataque += dano_final
                if log_fn:
                    log_fn(f"[Dano] {alvo['nome']} recebe {dano_final} de dano.")
                eventos.append({"acertou": True, "dano": dano_final, "critico": critico, "falha_critica": False, "ataque_total": ataque["total"]})
            else:
                if log_fn:
                    log_fn(f"[Erro] Ataque falhou! ({ataque['total']} vs CA {alvo['CA']})")
                eventos.append({"acertou": False, "dano": 0, "critico": False, "falha_critica": False, "ataque_total": ataque["total"]})

        return {
            'acertou': acertos > 0,
            'dano': dano_total_ataque,
            'PV_restante': alvo['PV'],
            'ataque_total': eventos[0]['ataque_total'] if eventos else 0,
            'dano_bruto': dano_total_ataque,
            'critico': any(e['critico'] for e in eventos),
            'falha_critica': any(e['falha_critica'] for e in eventos),
            'eventos': eventos,
            'acertos': acertos,
            'tipo_efeito': 'ataque',
        }
    
    def aplicar_resistencias(self, dano, alvo, log_fn=print):
        """
        Aplica resistências, fraquezas ou imunidades ao dano.
        :param dano: O valor original do dano.
        :param alvo: A ficha do alvo, que contém resistências, fraquezas e imunidades.
        :return: O dano final após a aplicação de resistências ou fraquezas.
        """
        tipo_dano = self.tipo_dano
        if tipo_dano in alvo['imunidades']:
            if log_fn:
                log_fn(f"[Defesa] {alvo['nome']} e imune a {tipo_dano}!")
            return 0
        elif tipo_dano in alvo['resistencias']:
            if log_fn:
                log_fn(f"[Defesa] {alvo['nome']} resiste a {tipo_dano}. Dano reduzido.")
            return dano // 2
        elif tipo_dano in alvo['fraquezas']:
            if log_fn:
                log_fn(f"[Vulneravel] {alvo['nome']} e vulneravel a {tipo_dano}. Dano dobrado!")
            return dano * 2
        else:
            return dano
