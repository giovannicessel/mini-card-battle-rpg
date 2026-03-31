import json


class Personagem:
    personagens = []

    def __init__(self, nome, tipo, classe, PV, CA, ataques, imunidades, fraquezas, resistencias):
        self.nome = nome                # Nome do personagem
        self.tipo = tipo                # Tipo de criatura (ex: Dragão, Goblin)
        self.classe = classe               # classe do personagem
        self.PV = PV                   # Pontos de vida
        self.CA = CA                    # Classe de armadura (defesa)
        self.ataques = ataques          # Lista de ataques
        self.imunidades = imunidades    # Lista de tipos de dano aos quais é imune
        self.fraquezas = fraquezas      # Lista de fraquezas (dano extra)
        self.resistencias = resistencias # Resistências a tipos de dano
    
    def exibir_ficha(self):
        print(f"Nome: {self.nome}")
        print(f"Tipo: {self.tipo}")
        print(f"classe: {self.classe}")
        print(f"PV: {self.PV}")
        print(f"CA: {self.CA}")
        print(f"Ataques: {', '.join(self.ataques)}")
        print(f"Imunidades: {', '.join(self.imunidades) if self.imunidades else 'Nenhuma'}")
        print(f"Fraquezas: {', '.join(self.fraquezas) if self.fraquezas else 'Nenhuma'}")
        print(f"Resistências: {', '.join(self.resistencias) if self.resistencias else 'Nenhuma'}")

    def salvar_ficha_json(self, filename):
        data = {
            "nome": self.nome,
            "tipo": self.tipo,
            "classe": self.classe,
            "pv": self.PV,
            "ca": self.CA,
            "ataques": self.ataques,
            "imunidades": self.imunidades,
            "fraquezas": self.fraquezas,
            "resistencias": self.resistencias
        }
        with open(filename, 'w') as file:
            json.dump(data, file, indent=4)
        print(f"✅ Ficha do personagem '{self.nome}' salva  em {filename}")

# Criando o personagem com todos os atributos necessários
elarion = Personagem(
    nome="Elarion",
    tipo="Humanoide",
    classe= "Mago",
    PV=18,
    CA=17,
    ataques=["raio de fogo"],
    imunidades=[],
    fraquezas=[],
    resistencias=[]
)

elarion.salvar_ficha_json("elarion.json")