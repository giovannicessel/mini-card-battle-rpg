import random
import re

class Dados:
    def __init__(self):
        pass
    
    def rolar(self, expressao):
        # Captura formatos como "1d20+4", "2d6-1", "1d20+5 vant", "1d20 des"
        padrao = r"^\s*(\d*)d(\d+)([+-]\d+)?\s*(vant|des)?\s*$"
        resultado = re.match(padrao, expressao)
        
        if resultado:
            qtd = int(resultado.group(1)) if resultado.group(1) else 1  # Número de dados
            faces = int(resultado.group(2))  # Número de faces do dado
            modificador = int(resultado.group(3)) if resultado.group(3) else 0  # Modificador (+4, -2, etc.)
            tipo_rolagem = resultado.group(4)  # Vantagem ou desvantagem (vant/des)
            
            rolagens = []
            detalhes = {}

            # Se houver apenas 1 dado e for especificado "vant" ou "des", usamos vantagem/desvantagem
            if qtd == 1 and tipo_rolagem:
                rolagem1 = random.randint(1, faces)
                rolagem2 = random.randint(1, faces)
                detalhes["rolagens_brutas"] = [rolagem1, rolagem2]

                if tipo_rolagem == "vant":
                    melhor = max(rolagem1, rolagem2)
                    rolagens.append(melhor)
                elif tipo_rolagem == "des":
                    pior = min(rolagem1, rolagem2)
                    rolagens.append(pior)
            else:
                # Rolagem normal (sem vantagem ou desvantagem ou para vários dados)
                rolagens = [random.randint(1, faces) for _ in range(qtd)]
            
            soma = sum(rolagens) + modificador  # Soma total com o modificador
            
            return {
                'total': soma,
                'rolagens': rolagens,
                'modificador': modificador,
                'tipo_rolagem': tipo_rolagem,
                'expressao': expressao.strip(),
                'detalhes': detalhes
            }
        else:
            raise ValueError("Expressão inválida. Use o formato 'XdY+Z vant' ou 'XdY+Z des', ex: '1d20+4 vant'.")
