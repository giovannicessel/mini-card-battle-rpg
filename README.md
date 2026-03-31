# Mini Card Battle RPG

Sistema de combate RPG em Python com HUD moderna, artes de personagens, efeitos visuais, status em tempo real e modo campanha.

## Recursos

- HUD gráfica com retratos, barra de vida com trilho em gradiente e dano flutuante
- Combate entre `Elarion` e inimigos (`Goblin`, `Aranha`, `Bugbear`)
- Modo `Duelo` e modo `Campanha` (sequência de lutas)
- Dificuldades: `Facil`, `Normal`, `Dificil`
- Animações configuráveis: `off`, `suave`, `completo`
- Velocidade configurável: `1x`, `1.5x`, `2x`
- Efeitos sonoros opcionais (beep no Windows)
- Status em tempo real:
  - `Critico`
  - `Falha critica`
  - `Queimando`
  - `Veneno`
- Relatório de combate com exportação para `.txt`
- Geração de executável `.exe` com script pronto

## Estrutura principal

- `hud_combate.py`: interface principal (menu + HUD + fluxo de combate)
- `combat_engine.py`: dados de dificuldade, inimigos, campanha e assets
- `ataque.py`: lógica dos ataques, críticos, efeitos e resistências
- `dados.py`: parser/rolagem de dados (`XdY+Z`, vantagem/desvantagem)
- `artes_cartas/`: imagens dos personagens e inimigos
- `build_exe.bat`: script para empacotar em `.exe`

## Requisitos

- Python 3.10+
- Dependências:
  - `pillow`

Instalação:

```bash
pip install -r requirements.txt
```

## Como executar

```bash
python hud_combate.py
```

Ao abrir, você pode configurar:

- modo (`duelo` ou `campanha`)
- dificuldade
- animações
- velocidade
- sons
- auto-batalha
- tema (`escuro` ou `claro`)

## Gerar executável (`.exe`)

No Windows:

```bat
build_exe.bat
```

O executável será gerado em:

- `dist/CombateRPG.exe`

## Controles e fluxo

- Selecione um ataque pelos botões na HUD
- O relatório lateral mostra os eventos em tempo real
- A seção de estatísticas mostra acertos, erros, críticos e dano total
- Em campanha, após cada vitória há recuperação parcial de vida e avanço para o próximo inimigo

## Observação sobre imagens

Arquivos esperados em `artes_cartas/`:

- `elarion.png` (ou `Elarion.png`)
- `goblin.png`
- `bugbear.png`
- `aranha.png` (fallback para `spider.png`)

## Repositório

- GitHub: [giovannicessel/mini-card-battle-rpg](https://github.com/giovannicessel/mini-card-battle-rpg)
