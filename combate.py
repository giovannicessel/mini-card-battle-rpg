import random
from colorama import Fore, Style, init

init(autoreset=True)

class Combate:
    def __init__(
        self,
        atacante,
        defensor,
        ataques_atacante,
        ataques_defensor,
        combatentes_controlados_usuario=None,
        efeitos_sonoros=False
    ):
        """
        Inicializa o combate entre dois personagens ou criaturas.
        :param atacante: Ficha do primeiro combatente.
        :param defensor: Ficha do segundo combatente.
        :param ataques_atacante: Lista de ataques disponíveis para o atacante.
        :param ataques_defensor: Lista de ataques disponíveis para o defensor.
        """
        self.atacante = atacante
        self.defensor = defensor
        self.ataques_atacante = ataques_atacante
        self.ataques_defensor = ataques_defensor
        self.combatentes_controlados_usuario = set(combatentes_controlados_usuario or [])
        self.efeitos_sonoros = efeitos_sonoros
        self._pv_iniciais = {
            self.atacante["nome"]: self.atacante["PV"],
            self.defensor["nome"]: self.defensor["PV"]
        }

    def _beep(self):
        if self.efeitos_sonoros:
            print("\a", end="", flush=True)

    def _barra_de_vida(self, combatente, largura=20):
        pv_atual = max(combatente["PV"], 0)
        pv_max = self._pv_iniciais[combatente["nome"]]
        percentual = 0 if pv_max <= 0 else pv_atual / pv_max
        preenchido = int(round(percentual * largura))
        preenchido = max(0, min(largura, preenchido))
        barra = "#" * preenchido + "-" * (largura - preenchido)
        return f"[{barra}] {pv_atual:>2}/{pv_max:<2} ({percentual * 100:>5.1f}%)"

    def _tag_status(self, combatente):
        pv_atual = max(combatente["PV"], 0)
        pv_max = self._pv_iniciais[combatente["nome"]]
        if pv_max <= 0:
            return "Sem vida"
        percentual = pv_atual / pv_max
        if percentual >= 0.7:
            return "Saudavel"
        if percentual >= 0.35:
            return "Ferido"
        if percentual > 0:
            return "Critico"
        return "Derrotado"

    def _cor_por_vida(self, combatente):
        pv_atual = max(combatente["PV"], 0)
        pv_max = self._pv_iniciais[combatente["nome"]]
        percentual = 0 if pv_max <= 0 else pv_atual / pv_max
        if percentual >= 0.7:
            return Fore.GREEN
        if percentual >= 0.35:
            return Fore.YELLOW
        if percentual > 0:
            return Fore.RED
        return Fore.MAGENTA

    def _exibir_hud(self):
        print("\n" + "=" * 64)
        for combatente in (self.atacante, self.defensor):
            cor = self._cor_por_vida(combatente)
            print(
                f"{combatente['nome']:<12} | {cor}{self._tag_status(combatente):<9}{Style.RESET_ALL} | "
                f"{cor}{self._barra_de_vida(combatente)}{Style.RESET_ALL}"
            )
        print("=" * 64 + "\n")

    def _selecionar_ataque_interativo(self, atacante, ataques_atacante):
        print(f"Escolha o ataque de {atacante['nome']}:")
        for i, ataque in enumerate(ataques_atacante, start=1):
            print(
                f"  {i}. {ataque.nome} "
                f"(ataque: {ataque.rolagem_ataque}, dano: {ataque.rolagem_dano}, tipo: {ataque.tipo_dano})"
            )

        while True:
            escolha = input("Digite o numero do ataque: ").strip()
            if escolha.isdigit():
                indice = int(escolha) - 1
                if 0 <= indice < len(ataques_atacante):
                    return ataques_atacante[indice]
            print("Opcao invalida. Tente novamente.")

    def rolar_iniciativa(self):
        """
        Rola iniciativa para decidir quem começa o combate.
        :return: O combatente que inicia o combate.
        """
        dado_atacante = random.randint(1, 20)
        dado_defensor = random.randint(1, 20)
        iniciativa_atacante = dado_atacante + self.atacante['mod_iniciativa']
        iniciativa_defensor = dado_defensor + self.defensor['mod_iniciativa']
        
        print(
            f"[D20] Iniciativa {self.atacante['nome']}: "
            f"{dado_atacante} {self.atacante['mod_iniciativa']:+d} = {iniciativa_atacante}"
        )
        print(
            f"[D20] Iniciativa {self.defensor['nome']}: "
            f"{dado_defensor} {self.defensor['mod_iniciativa']:+d} = {iniciativa_defensor}"
        )
        
        if iniciativa_atacante >= iniciativa_defensor:
            print(f"[Inicio] {self.atacante['nome']} comeca o combate!")
            self._beep()
            return self.atacante, self.defensor, self.ataques_atacante, self.ataques_defensor
        else:
            print(f"[Inicio] {self.defensor['nome']} comeca o combate!")
            self._beep()
            return self.defensor, self.atacante, self.ataques_defensor, self.ataques_atacante

    def executar_turno(self, atacante, defensor, ataques_atacante):
        """
        Executa o turno de um combatente, escolhendo um ataque aleatoriamente.
        :param atacante: O combatente que está atacando neste turno.
        :param defensor: O alvo do ataque.
        :param ataques_atacante: A lista de ataques disponíveis para o atacante.
        :return: O resultado do turno.
        """
        if atacante["nome"] in self.combatentes_controlados_usuario:
            ataque = self._selecionar_ataque_interativo(atacante, ataques_atacante)
        else:
            ataque = random.choice(ataques_atacante)
        print(f"{atacante['nome']} usa {ataque.nome} contra {defensor['nome']}!")
        return ataque.executar(atacante, defensor, efeitos_sonoros=self.efeitos_sonoros)
    
    def verificar_morte(self, combatente):
        """
        Verifica se o combatente foi derrotado (PV <= 0).
        :param combatente: O combatente cujo PV está sendo verificado.
        :return: True se o combatente foi derrotado, False caso contrário.
        """
        return combatente['PV'] <= 0

    def iniciar(self):
        """
        Inicia o combate entre os dois combatentes.
        """
        print("\n===== ARENA DE COMBATE =====")
        self._exibir_hud()

        # Determina quem começa o combate
        combatente_1, combatente_2, ataques_1, ataques_2 = self.rolar_iniciativa()
        turno = 1
        
        while True:
            print(f"\n--- Rodada {turno} ---")
            # Turno do combatente 1
            print(f"\n[Turno] {combatente_1['nome']}")
            self.executar_turno(combatente_1, combatente_2, ataques_1)
            self._exibir_hud()
            if self.verificar_morte(combatente_2):
                print(f"\n[Vitoria] {combatente_2['nome']} foi derrotado! {combatente_1['nome']} vence o combate!")
                self._beep()
                break
            
            # Turno do combatente 2
            print(f"\n[Turno] {combatente_2['nome']}")
            self.executar_turno(combatente_2, combatente_1, ataques_2)
            self._exibir_hud()
            if self.verificar_morte(combatente_1):
                print(f"\n[Vitoria] {combatente_1['nome']} foi derrotado! {combatente_2['nome']} vence o combate!")
                self._beep()
                break

            turno += 1
