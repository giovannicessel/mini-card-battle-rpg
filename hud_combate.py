"""
Interface de combate (HUD) com menu inicial, campanha, temas, sons e estatisticas.
"""
from __future__ import annotations

import random
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from ataque import Ataque

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

from combat_engine import (
    CAMPANHA_ORDEM,
    DIFICULDADE,
    QUEIMADURA_DADO,
    QUEIMADURA_TURNOS,
    RECUPERACAO_ENTRE_LUTAS,
    caminhos_retratos,
    criar_ataques_elarion,
    criar_elarion,
    criar_inimigo,
    diagnosticar_assets,
)


def _tentar_som(evento: str, habilitado: bool) -> None:
    if not habilitado:
        return
    try:
        import winsound

        mapa = {
            "turno": (880, 90),
            "acerto": (660, 70),
            "critico": (1200, 120),
            "vitoria": (988, 200),
            "derrota": (220, 350),
        }
        if evento in mapa:
            f, d = mapa[evento]
            winsound.Beep(f, d)
    except Exception:
        pass


def _icone_ataque(nome: str) -> str:
    n = nome.lower()
    if "fogo" in n or "ardente" in n:
        return "🔥"
    if "gelo" in n or "frio" in n:
        return "❄️"
    if "cura" in n:
        return "💚"
    if "escudo" in n:
        return "🛡️"
    return "✨"


class Tema:
    ESCURO = {
        "janela": "#10131A",
        "painel": "#171C25",
        "texto": "#F3F7FF",
        "texto_sec": "#E6EEFF",
        "accent": "#2D9CFF",
        "borda_neutra": "#2A3344",
        "borda_canvas": "#293349",
        "canvas_bg": "#0F141D",
        "relatorio_bg": "#121722",
        "relatorio_log": "#0D1119",
        "relatorio_titulo": "#97C8FF",
        "turno": "#7FC2FF",
        "dano_txt": "#F9BE70",
        "status": "#8FD3FF",
        "stats": "#B8C8E0",
    }
    CLARO = {
        "janela": "#F4F6FA",
        "painel": "#FFFFFF",
        "texto": "#1A2332",
        "texto_sec": "#2D3A4D",
        "accent": "#0B6BCB",
        "borda_neutra": "#D0D7E2",
        "borda_canvas": "#C5CED9",
        "canvas_bg": "#E8ECF2",
        "relatorio_bg": "#FFFFFF",
        "relatorio_log": "#F8FAFC",
        "relatorio_titulo": "#0B6BCB",
        "turno": "#0B6BCB",
        "dano_txt": "#C45C00",
        "status": "#0066AA",
        "stats": "#3D4F66",
    }


class MenuInicial(tk.Frame):
    def __init__(self, master, on_iniciar):
        super().__init__(master, bg=Tema.ESCURO["janela"])
        self.on_iniciar = on_iniciar
        self.pack(fill="both", expand=True)

        pad = {"bg": Tema.ESCURO["janela"]}
        tk.Label(self, text="Combate RPG", font=("Segoe UI Semibold", 22), fg=Tema.ESCURO["accent"], **pad).pack(pady=(40, 8))
        tk.Label(self, text="Configure e inicie", font=("Segoe UI", 12), fg=Tema.ESCURO["texto_sec"], **pad).pack()

        f = tk.Frame(self, bg=Tema.ESCURO["janela"])
        f.pack(pady=24)

        self.modo = tk.StringVar(value="duelo")
        tk.Label(f, text="Modo", font=("Segoe UI Semibold", 11), **pad).grid(row=0, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.modo, values=["duelo", "campanha"], width=18, state="readonly").grid(row=0, column=1, padx=12)

        self.dificuldade = tk.StringVar(value="Normal")
        tk.Label(f, text="Dificuldade", font=("Segoe UI Semibold", 11), **pad).grid(row=1, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.dificuldade, values=["Facil", "Normal", "Dificil"], width=18, state="readonly").grid(row=1, column=1, padx=12)

        self.animacao = tk.StringVar(value="completo")
        tk.Label(f, text="Animacoes", font=("Segoe UI Semibold", 11), **pad).grid(row=2, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.animacao, values=["off", "suave", "completo"], width=18, state="readonly").grid(row=2, column=1, padx=12)

        self.velocidade = tk.StringVar(value="1x")
        tk.Label(f, text="Velocidade", font=("Segoe UI Semibold", 11), **pad).grid(row=3, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.velocidade, values=["1x", "1.5x", "2x"], width=18, state="readonly").grid(row=3, column=1, padx=12)

        self.sons = tk.BooleanVar(value=True)
        tk.Checkbutton(f, text="Efeitos sonoros", variable=self.sons, bg=Tema.ESCURO["janela"], fg=Tema.ESCURO["texto"], selectcolor="#1A2130", activebackground=Tema.ESCURO["janela"]).grid(row=4, column=1, sticky="w", pady=6)

        self.auto = tk.BooleanVar(value=False)
        tk.Checkbutton(f, text="Auto-batalha (Elarion)", variable=self.auto, bg=Tema.ESCURO["janela"], fg=Tema.ESCURO["texto"], selectcolor="#1A2130", activebackground=Tema.ESCURO["janela"]).grid(row=5, column=1, sticky="w")

        self.tema_ui = tk.StringVar(value="escuro")
        tk.Label(f, text="Tema", font=("Segoe UI Semibold", 11), **pad).grid(row=6, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.tema_ui, values=["escuro", "claro"], width=18, state="readonly").grid(row=6, column=1, padx=12)

        self.inimigo_duelo = tk.StringVar(value="Goblin")
        tk.Label(f, text="Inimigo (duelo)", font=("Segoe UI Semibold", 11), **pad).grid(row=7, column=0, sticky="w", pady=4)
        ttk.Combobox(f, textvariable=self.inimigo_duelo, values=["Goblin", "Bugbear", "Aranha"], width=18, state="readonly").grid(row=7, column=1, padx=12)

        tk.Button(
            self,
            text="Iniciar",
            command=self._clicar,
            bg="#2D9CFF",
            fg="#08111F",
            font=("Segoe UI Semibold", 12),
            padx=28,
            pady=10,
            bd=0,
        ).pack(pady=28)

        self._mostrar_diag()

    def _mostrar_diag(self):
        linhas = ["Assets:"]
        for nome, caminho, ok in diagnosticar_assets():
            linhas.append(f"  [{nome}] {'OK' if ok else 'FALTANDO'} — {caminho}")
        tk.Label(self, text="\n".join(linhas), font=("Consolas", 9), fg="#98A7BE", bg=Tema.ESCURO["janela"], justify="left").pack(pady=8)

    def _clicar(self):
        vel = self.velocidade.get()
        mult_vel = {"1x": 1.0, "1.5x": 1.5, "2x": 2.0}.get(vel, 1.0)
        cfg = {
            "modo": self.modo.get(),
            "dificuldade": self.dificuldade.get(),
            "animacao": self.animacao.get(),
            "velocidade_mult": mult_vel,
            "sons": self.sons.get(),
            "auto": self.auto.get(),
            "tema": self.tema_ui.get(),
            "inimigo_duelo": self.inimigo_duelo.get(),
        }
        self.on_iniciar(cfg)


class HudCombate(tk.Frame):
    def __init__(self, master, settings: dict):
        super().__init__(master, bg="#10131A")
        self.settings = settings
        self.tema = Tema.CLARO if settings.get("tema") == "claro" else Tema.ESCURO
        self.configure(bg=self.tema["janela"])

        self.vel_mult = float(settings.get("velocidade_mult", 1.0))
        self.anim_level = settings.get("animacao", "completo")
        self.sons = settings.get("sons", True)
        self.auto_battle = settings.get("auto", False)
        self.modo_campanha = settings.get("modo") == "campanha"
        self.dificuldade = settings.get("dificuldade", "Normal")
        self.inimigo_duelo = settings.get("inimigo_duelo", "Goblin")
        self.mult_dano_inimigo = DIFICULDADE.get(self.dificuldade, DIFICULDADE["Normal"])["mult_dano_inimigo"]

        self.mago = criar_elarion(self.dificuldade)
        self.ataques_mago = criar_ataques_elarion()
        self.campaign_stage = 0
        self.inimigo_nome = CAMPANHA_ORDEM[0] if self.modo_campanha else self.inimigo_duelo
        self.inimigo, self.ataques_inimigo = criar_inimigo(self.inimigo_nome, self.dificuldade)

        self.pv_max = {}
        self.combate_encerrado = False
        self.cor_turno = self.tema["accent"]
        self.cor_fundo_janela = self.tema["janela"]
        self.cor_fundo_painel = self.tema["painel"]
        self.cor_neutra_borda = self.tema["borda_neutra"]

        self.caminhos_retratos = {**caminhos_retratos(), "Elarion": Path(__file__).parent / "artes_cartas" / "elarion.png"}
        alt_elarion = Path(__file__).parent / "artes_cartas" / "Elarion.png"
        if alt_elarion.exists():
            self.caminhos_retratos["Elarion"] = alt_elarion

        self.status_icons = {
            "critico": "✨ Critico",
            "falha": "💥 Falha critica",
            "queimando": "🔥 Queimando",
            "veneno": "☠️ Veneno",
        }

        self.stats = {
            "turnos": 0,
            "elarion": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
            "inimigo": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
        }

        self.stats_var = tk.StringVar(value="")

        self.pack(fill="both", expand=True)
        self._criar_layout()
        self._reiniciar_combate()

        self.master.bind("<Configure>", self._on_resize)

    def _ms(self, ms: float) -> int:
        anim = self.anim_level
        if anim == "off":
            return 0
        base = ms
        if anim == "suave":
            base *= 0.55
        return max(0, int(base / self.vel_mult))

    def _criar_layout(self):
        cabecalho = tk.Frame(self, bg=self.cor_fundo_janela)
        cabecalho.pack(fill="x", padx=12, pady=(10, 6))

        modo_txt = "Campanha" if self.modo_campanha else "Duelo"
        tk.Label(cabecalho, text=f"{modo_txt} | {self.dificuldade}", fg=self.tema["texto_sec"], bg=self.cor_fundo_janela, font=("Segoe UI Semibold", 11)).pack(side="left")

        tk.Button(
            cabecalho,
            text="Exportar relatorio",
            command=self._exportar_log,
            bg=self.tema["accent"],
            fg="#08111F" if self.tema == Tema.ESCURO else "#FFFFFF",
            font=("Segoe UI", 9),
            bd=0,
            padx=8,
            pady=4,
        ).pack(side="right", padx=4)

        tk.Button(
            cabecalho,
            text="Menu",
            command=self._voltar_menu,
            bg="#3D4F66",
            fg="#FFFFFF",
            font=("Segoe UI", 9),
            bd=0,
            padx=8,
            pady=4,
        ).pack(side="right")

        if not self.modo_campanha:
            tk.Label(cabecalho, text="Inimigo:", fg=self.tema["texto_sec"], bg=self.cor_fundo_janela, font=("Segoe UI Semibold", 11)).pack(side="left", padx=(16, 0))
            self.inimigo_selecionado = tk.StringVar(value=self.inimigo_duelo)
            ttk.Combobox(
                cabecalho,
                textvariable=self.inimigo_selecionado,
                state="readonly",
                values=["Goblin", "Bugbear", "Aranha"],
                width=12,
            ).pack(side="left", padx=8)
            tk.Button(
                cabecalho,
                text="Novo combate",
                command=self._reiniciar_combate,
                bg=self.tema["accent"],
                fg="#08111F" if self.tema == Tema.ESCURO else "#FFFFFF",
                padx=10,
                pady=5,
                bd=0,
            ).pack(side="left")

        corpo = tk.Frame(self, bg=self.cor_fundo_janela)
        corpo.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        esquerda = tk.Frame(corpo, bg=self.cor_fundo_janela)
        esquerda.pack(side="left", fill="both", expand=True)

        direita = tk.Frame(corpo, bg=self.tema["relatorio_bg"], width=330, bd=0, highlightthickness=1, highlightbackground=self.cor_neutra_borda)
        direita.pack(side="right", fill="y", padx=(10, 0))
        direita.pack_propagate(False)

        tk.Label(direita, text="Relatorio de combate", fg=self.tema["relatorio_titulo"], bg=self.tema["relatorio_bg"], font=("Segoe UI Semibold", 11)).pack(anchor="w", padx=10, pady=(8, 4))

        self.log_text = tk.Text(
            direita,
            height=22,
            bg=self.tema["relatorio_log"],
            fg=self.tema["texto"],
            font=("Cascadia Code", 10),
            wrap="word",
            bd=0,
        )
        self.log_text.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        self.log_text.configure(state="disabled")

        tk.Label(direita, textvariable=self.stats_var, fg=self.tema["stats"], bg=self.tema["relatorio_bg"], font=("Segoe UI", 9), justify="left").pack(anchor="w", padx=10, pady=(0, 10))

        topo = tk.Frame(esquerda, bg=self.cor_fundo_janela)
        topo.pack(fill="both", expand=True, padx=4, pady=10)

        self.painel_mago = self._criar_painel_combatente(topo, self.mago["nome"])
        self.painel_mago["frame"].pack(side="left", expand=True, fill="both", padx=(0, 6))
        self.painel_inimigo = self._criar_painel_combatente(topo, self.inimigo["nome"])
        self.painel_inimigo["frame"].pack(side="left", expand=True, fill="both", padx=(6, 0))

        self.turno_var = tk.StringVar(value="Turno atual: --")
        self.turno_label = tk.Label(
            esquerda,
            textvariable=self.turno_var,
            fg=self.tema["turno"],
            bg=self.cor_fundo_janela,
            font=("Segoe UI Semibold", 12),
        )
        self.turno_label.pack(anchor="w", padx=12, pady=(0, 6))

        controles = tk.Frame(esquerda, bg=self.cor_fundo_janela)
        controles.pack(fill="x", padx=12, pady=(0, 8))
        tk.Label(controles, text="Escolha o ataque:", fg=self.tema["texto_sec"], bg=self.cor_fundo_janela, font=("Segoe UI Semibold", 11)).pack(anchor="w")

        self.area_botoes = tk.Frame(controles, bg=self.cor_fundo_janela)
        self.area_botoes.pack(fill="x", pady=4)
        self.botoes_ataque = []
        for atk in self.ataques_mago:
            ic = _icone_ataque(atk.nome)
            texto = f"{ic} {atk.nome} ({atk.rolagem_ataque} | {atk.rolagem_dano}"
            if atk.quantidade_ataques > 1:
                texto += f" x{atk.quantidade_ataques}"
            texto += ")"
            btn = tk.Button(
                self.area_botoes,
                text=texto,
                command=lambda a=atk: self._turno_jogador(a),
                bg="#1D2635" if self.tema == Tema.ESCURO else "#E8ECF2",
                fg=self.tema["texto"],
                activebackground=self.tema["accent"],
                activeforeground="#08111F",
                bd=0,
                padx=10,
                pady=7,
            )
            btn.pack(side="left", padx=6)
            self.botoes_ataque.append(btn)

    def _on_resize(self, _event=None):
        pass

    def _voltar_menu(self):
        for w in self.master.winfo_children():
            w.destroy()
        MenuInicial(self.master, lambda c: HudCombate(self.master, c))

    def _carregar_imagem(self, path_imagem, largura=320, altura=380):
        if not path_imagem.exists():
            if path_imagem.name.lower() == "aranha.png":
                alt = path_imagem.parent / "spider.png"
                if alt.exists():
                    path_imagem = alt
                else:
                    return None
            else:
                return None
        if Image is not None and ImageTk is not None:
            img = Image.open(path_imagem)
            img.thumbnail((largura, altura))
            return ImageTk.PhotoImage(img)
        img = tk.PhotoImage(file=str(path_imagem))
        fator_x = max(1, img.width() // largura)
        fator_y = max(1, img.height() // altura)
        return img.subsample(fator_x, fator_y)

    def _criar_painel_combatente(self, parent, nome):
        frame = tk.Frame(parent, bg=self.cor_fundo_painel, bd=0, relief="flat", highlightthickness=2, highlightbackground=self.cor_neutra_borda)
        title = tk.Label(frame, text=nome, fg=self.tema["texto"], bg=self.cor_fundo_painel, font=("Segoe UI Semibold", 15))
        title.pack(pady=(8, 6))

        canvas = tk.Canvas(frame, width=330, height=390, bg=self.tema["canvas_bg"], bd=0, highlightthickness=1, highlightbackground=self.tema["borda_canvas"])
        canvas.pack(pady=4, fill="x", expand=True)

        path_imagem = self.caminhos_retratos.get(nome)
        try:
            img = self._carregar_imagem(path_imagem) if path_imagem else None
            if img:
                canvas.create_image(165, 195, image=img, anchor="center", tags=("retrato",))
                canvas.image = img
            else:
                canvas.create_text(165, 195, text=f"Imagem nao encontrada:\n{path_imagem.name if path_imagem else '—'}", fill="#888888")
        except Exception:
            canvas.create_text(165, 195, text="Erro ao carregar imagem", fill="#888888")

        vida_var = tk.StringVar(value="❤ 0/0")
        dano_var = tk.StringVar(value="Dano: 0")
        status_var = tk.StringVar(value="Status: --")

        barra_canvas = tk.Canvas(frame, width=360, height=24, bg=self.cor_fundo_painel, bd=0, highlightthickness=0)
        barra_canvas.pack(pady=(10, 4))
        self._desenhar_trilho_gradiente(barra_canvas)
        fill_id = barra_canvas.create_rectangle(2, 2, 2, 22, fill="#39D98A", outline="")

        tk.Label(frame, textvariable=vida_var, fg=self.tema["texto"], bg=self.cor_fundo_painel, font=("Segoe UI Semibold", 12)).pack()
        tk.Label(frame, textvariable=dano_var, fg=self.tema["dano_txt"], bg=self.cor_fundo_painel, font=("Segoe UI", 11)).pack(pady=(2, 8))
        tk.Label(frame, textvariable=status_var, fg=self.tema["status"], bg=self.cor_fundo_painel, font=("Segoe UI", 10)).pack(pady=(0, 8))

        return {
            "frame": frame,
            "titulo": title,
            "canvas": canvas,
            "barra_canvas": barra_canvas,
            "barra_fill": fill_id,
            "barra_valor_atual": 0.0,
            "barra_largura": 356,
            "vida_var": vida_var,
            "dano_var": dano_var,
            "status_var": status_var,
        }

    def _desenhar_trilho_gradiente(self, canvas):
        largura = 360
        altura = 24
        canvas.delete("grad")
        for x in range(2, largura - 2):
            t = (x - 2) / max(1, (largura - 4))
            r = int(42 + (24 - 42) * t)
            g = int(52 + (30 - 52) * t)
            b = int(73 + (44 - 73) * t)
            cor = f"#{r:02x}{g:02x}{b:02x}"
            canvas.create_line(x, 2, x, altura - 2, fill=cor, tags=("grad",))
        canvas.create_rectangle(1, 1, largura - 1, altura - 1, outline="#2A3344", width=1, tags=("grad",))

    def _atualizar_turno_visual(self, nome_combatente):
        self.turno_var.set(f"Turno atual: {nome_combatente}")
        if self.anim_level == "off":
            if nome_combatente == self.mago["nome"]:
                self.painel_mago["frame"].configure(highlightbackground=self.cor_turno)
                self.painel_inimigo["frame"].configure(highlightbackground=self.cor_neutra_borda)
            else:
                self.painel_inimigo["frame"].configure(highlightbackground=self.cor_turno)
                self.painel_mago["frame"].configure(highlightbackground=self.cor_neutra_borda)
            return
        if nome_combatente == self.mago["nome"]:
            self._transicao_turno(self.painel_mago["frame"], self.painel_inimigo["frame"])
        else:
            self._transicao_turno(self.painel_inimigo["frame"], self.painel_mago["frame"])
        _tentar_som("turno", self.sons)

    def _transicao_turno(self, frame_ativo, frame_inativo):
        frame_inativo.configure(highlightbackground=self.cor_neutra_borda)
        cores = ["#21537D", "#2D9CFF", "#57B2FF", "#2D9CFF"]
        delay = self._ms(65)
        self._animar_borda(frame_ativo, cores, delay)

    def _animar_borda(self, frame, cores, atraso):
        if not cores:
            frame.configure(highlightbackground=self.cor_turno)
            return
        frame.configure(highlightbackground=cores[0])
        if atraso <= 0:
            self._animar_borda(frame, cores[1:], atraso)
            return
        self.after(atraso, lambda: self._animar_borda(frame, cores[1:], atraso))

    def _log(self, texto):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", texto + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _exportar_log(self):
        conteudo = self.log_text.get("1.0", "end")
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt")],
            initialfile=f"combate_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(conteudo)
            messagebox.showinfo("Exportar", f"Salvo em:\n{path}")

    def _cor_barra(self, percentual):
        if percentual >= 0.7:
            return "#39D98A"
        if percentual >= 0.35:
            return "#FFCC66"
        return "#FF6B6B"

    def _atualizar_painel(self, combatente, painel):
        maximo = self.pv_max[combatente["nome"]]
        atual = max(0, combatente["PV"])
        percentual = 0 if maximo <= 0 else atual / maximo
        valor_atual = float(painel["barra_valor_atual"])
        passos = 16 if self.anim_level != "off" else 1
        delta = (atual - valor_atual) / passos
        if abs(delta) < 0.01 or passos == 1:
            self._set_barra_valor(painel, atual, maximo)
        else:
            self._animar_barra(painel, valor_atual, atual, delta, passos, maximo)
        self._set_cor_barra(painel, self._cor_barra(percentual))
        painel["vida_var"].set(f"❤ {atual}/{maximo}")

    def _set_cor_barra(self, painel, cor):
        painel["barra_canvas"].itemconfigure(painel["barra_fill"], fill=cor)

    def _set_barra_valor(self, painel, valor, maximo):
        maximo = max(1, maximo)
        proporcao = max(0.0, min(1.0, valor / maximo))
        largura_preenchida = 2 + proporcao * painel["barra_largura"]
        painel["barra_canvas"].coords(painel["barra_fill"], 2, 2, largura_preenchida, 22)
        painel["barra_valor_atual"] = float(valor)

    def _animar_barra(self, painel, atual, alvo, delta, restante, maximo):
        novo = atual + delta
        if restante <= 1:
            self._set_barra_valor(painel, alvo, maximo)
            return
        self._set_barra_valor(painel, novo, maximo)
        self.after(self._ms(18), lambda: self._animar_barra(painel, novo, alvo, delta, restante - 1, maximo))

    def _atualizar_hud(self):
        self._atualizar_painel(self.mago, self.painel_mago)
        self._atualizar_painel(self.inimigo, self.painel_inimigo)

    def _atualizar_stats_label(self):
        e = self.stats["elarion"]
        i = self.stats["inimigo"]
        self.stats_var.set(
            f"Elarion — acertos {e['acertos']} | erros {e['erros']} | crit {e['criticos']} | dano {e['dano_causado']}\n"
            f"{self.inimigo['nome']} — acertos {i['acertos']} | erros {i['erros']} | crit {i['criticos']} | dano {i['dano_causado']}\n"
            f"Turnos: {self.stats['turnos']}"
        )

    def _set_botoes(self, habilitado):
        estado = "normal" if habilitado else "disabled"
        for btn in self.botoes_ataque:
            btn.configure(state=estado)

    def _animar_entrada_botoes(self):
        if self.anim_level == "off":
            return
        for i, btn in enumerate(self.botoes_ataque):
            btn.configure(bg="#151B28" if self.tema == Tema.ESCURO else "#DDE3EC", fg="#98A7BE" if self.tema == Tema.ESCURO else self.tema["texto"])
            self.after(self._ms(60 * i), lambda b=btn: self._pulse_botao(b, 0))

    def _pulse_botao(self, btn, etapa):
        if self.anim_level == "off":
            return
        if self.tema == Tema.ESCURO:
            sequencia_bg = ["#1A2130", "#202B3D", "#26344A", "#1D2635"]
            sequencia_fg = ["#B8C5D8", "#D2DEEF", "#E6EEFF", "#E6EEFF"]
        else:
            sequencia_bg = ["#E8ECF2", "#DCE4EE", "#D0DAE8", "#E8ECF2"]
            sequencia_fg = [self.tema["texto"]] * 4
        if etapa >= len(sequencia_bg):
            return
        btn.configure(bg=sequencia_bg[etapa], fg=sequencia_fg[etapa])
        self.after(self._ms(55), lambda: self._pulse_botao(btn, etapa + 1))

    def _atualizar_status_visual(self):
        self.painel_mago["status_var"].set(self._montar_status_texto(self.mago))
        self.painel_inimigo["status_var"].set(self._montar_status_texto(self.inimigo))

    def _montar_status_texto(self, combatente):
        ativos = []
        if combatente.get("_critico_ativo"):
            ativos.append(self.status_icons["critico"])
        if combatente.get("_falha_ativa"):
            ativos.append(self.status_icons["falha"])
        if combatente.get("_queimando_turnos", 0) > 0:
            ativos.append(f"{self.status_icons['queimando']} ({combatente['_queimando_turnos']})")
        if combatente.get("_veneno_turnos", 0) > 0:
            ativos.append(f"{self.status_icons['veneno']} ({combatente['_veneno_turnos']})")
        return "Status: " + (" | ".join(ativos) if ativos else "--")

    def _reset_status_temporarios(self, combatente):
        combatente["_critico_ativo"] = False
        combatente["_falha_ativa"] = False

    def _aplicar_veneno_inicio_turno(self, combatente, painel_alvo):
        if combatente.get("_veneno_turnos", 0) <= 0:
            return
        dano = random.randint(1, 4)
        combatente["PV"] = max(0, combatente["PV"] - dano)
        combatente["_veneno_turnos"] = max(0, combatente["_veneno_turnos"] - 1)
        painel_alvo["dano_var"].set(f"Dano: -{dano} (veneno)")
        self._log(f"[Status] {combatente['nome']} sofre {dano} de veneno.")
        self._animar_dano(painel_alvo["frame"])
        self._animar_numero_dano(painel_alvo["canvas"], dano)
        self._atualizar_hud()
        self._atualizar_status_visual()

    def _aplicar_queimadura_inicio_turno(self, combatente, painel_alvo):
        turnos = combatente.get("_queimando_turnos", 0)
        if turnos <= 0:
            return
        dano = random.randint(QUEIMADURA_DADO[0], QUEIMADURA_DADO[1])
        combatente["PV"] = max(0, combatente["PV"] - dano)
        combatente["_queimando_turnos"] = max(0, turnos - 1)
        painel_alvo["dano_var"].set(f"Dano: -{dano} (fogo)")
        self._log(f"[Status] {combatente['nome']} sofre {dano} de queimadura.")
        self._animar_dano(painel_alvo["frame"])
        self._animar_numero_dano(painel_alvo["canvas"], dano)
        self._atualizar_hud()
        self._atualizar_status_visual()

    def _passiva_goblin_esquiva(self):
        if self.inimigo.get("_passiva") != "evasivo":
            return
        if random.random() < 0.12:
            self.inimigo["CA"] += 4
            self._log("[Passiva] Goblin se esquiva! (+4 CA neste ataque)")

    def _restaurar_ca_goblin(self):
        if self.inimigo.get("_passiva") == "evasivo":
            self.inimigo["CA"] = self.inimigo.get("_ca_base", self.inimigo["CA"])

    def _registrar_stats_ataque(self, atacante, resultado, ataque: Ataque):
        if ataque.tipo_efeito != "ataque":
            return
        alvo_stats = "elarion" if atacante["nome"] == self.inimigo["nome"] else "inimigo"
        atk_stats = "inimigo" if alvo_stats == "elarion" else "elarion"
        if resultado.get("dano", 0) > 0:
            self.stats[atk_stats]["dano_causado"] += resultado["dano"]
            self.stats[alvo_stats]["dano_recebido"] += resultado["dano"]
        if resultado.get("acertou"):
            self.stats[atk_stats]["acertos"] += 1
        else:
            self.stats[atk_stats]["erros"] += 1
        if resultado.get("critico"):
            self.stats[atk_stats]["criticos"] += 1
        self._atualizar_stats_label()

    def _executar_ataque(self, atacante, alvo, ataque: Ataque):
        self._reset_status_temporarios(atacante)
        anim = self.anim_level != "off"
        self._log(f"{atacante['nome']} usa {ataque.nome}!")
        mult = self.mult_dano_inimigo if atacante["nome"] == self.inimigo["nome"] else 1.0

        if atacante["nome"] == self.mago["nome"] and alvo["nome"] == self.inimigo["nome"]:
            self._passiva_goblin_esquiva()

        resultado = ataque.executar(
            atacante,
            alvo,
            efeitos_sonoros=False,
            log_fn=self._log,
            animacao=anim,
            mult_dano=mult,
        )

        self._registrar_stats_ataque(atacante, resultado, ataque)

        if resultado.get("critico"):
            atacante["_critico_ativo"] = True
            _tentar_som("critico", self.sons)
        if resultado.get("falha_critica"):
            atacante["_falha_ativa"] = True
        if ataque.tipo_dano == "fogo" and resultado.get("dano", 0) > 0 and ataque.tipo_efeito == "ataque":
            alvo["_queimando_turnos"] = QUEIMADURA_TURNOS

        tipo = resultado.get("tipo_efeito", "ataque")
        if tipo == "cura":
            self.painel_mago["dano_var"].set(f"+{resultado.get('cura', 0)} PV")
            self._flash_cor(self.painel_mago["frame"], ["#1A3D2A", "#1E4A32", self.cor_fundo_painel])
        elif tipo == "buff_escudo":
            self.painel_mago["dano_var"].set(f"Escudo +{resultado.get('escudo', 0)}")
            self._flash_cor(self.painel_mago["frame"], ["#1A2A4A", "#22335C", self.cor_fundo_painel])
        elif atacante["nome"] == self.mago["nome"]:
            self.painel_inimigo["dano_var"].set(f"Dano: -{resultado['dano']}")
            self._animar_dano(self.painel_inimigo["frame"])
            self._animar_numero_dano(self.painel_inimigo["canvas"], resultado["dano"])
            if resultado["dano"] > 0:
                _tentar_som("acerto", self.sons)
        else:
            self.painel_mago["dano_var"].set(f"Dano: -{resultado['dano']}")
            self._animar_dano(self.painel_mago["frame"])
            self._animar_numero_dano(self.painel_mago["canvas"], resultado["dano"])
            if resultado["dano"] > 0:
                _tentar_som("acerto", self.sons)

        if atacante["nome"] == self.inimigo["nome"] and self.inimigo.get("_passiva") == "brutal":
            self.inimigo["_contador_brutal"] = self.inimigo.get("_contador_brutal", 0) + 1
            if self.inimigo["_contador_brutal"] % 3 == 0 and resultado.get("dano", 0) > 0:
                extra = random.randint(1, 6)
                self.mago["PV"] = max(0, self.mago["PV"] - extra)
                self._log(f"[Passiva] Bugbear brutal! +{extra} de dano extra.")
                self.painel_mago["dano_var"].set(f"Dano: -{extra} (brutal)")
                self._animar_numero_dano(self.painel_mago["canvas"], extra)

        if (
            atacante["nome"] == self.inimigo["nome"]
            and ataque.tipo_dano == "veneno"
            and resultado.get("dano", 0) > 0
        ):
            self.mago["_veneno_turnos"] = max(self.mago.get("_veneno_turnos", 0), 2)

        if tipo == "ataque":
            if resultado["dano"] > 0:
                self._log(f"-> {alvo['nome']} perdeu {resultado['dano']} PV.")
            else:
                self._log(f"-> {alvo['nome']} nao sofreu dano.")

        self._restaurar_ca_goblin()

        self._atualizar_hud()
        self._atualizar_status_visual()
        return resultado

    def _animar_dano(self, frame):
        if self.anim_level == "off":
            return
        cores = ["#3A2530", "#4F2936", "#623041", "#4F2936", "#3A2530", self.cor_fundo_painel]
        self._aplicar_cores_suaves(frame, cores, self._ms(42))

    def _flash_cor(self, frame, cores):
        if self.anim_level == "off":
            return
        self._aplicar_cores_suaves(frame, cores + [self.cor_fundo_painel], self._ms(38))

    def _aplicar_cores_suaves(self, frame, cores, atraso):
        if not cores:
            return
        frame.configure(bg=cores[0])
        self.after(atraso, lambda: self._aplicar_cores_suaves(frame, cores[1:], atraso))

    def _animar_numero_dano(self, canvas, dano):
        if dano <= 0:
            return
        item = canvas.create_text(165, 300, text=f"-{dano}", fill="#FF7B7B", font=("Segoe UI", 24, "bold"))
        self._subir_dano(canvas, item, 0)

    def _subir_dano(self, canvas, item, etapa):
        if etapa >= 24:
            canvas.delete(item)
            return
        canvas.move(item, 0, -3)
        tons = ["#FF7B7B", "#FF9595", "#FFB3B3", "#FFD0D0"]
        cor = tons[min(3, etapa // 6)]
        canvas.itemconfigure(item, fill=cor)
        self.after(self._ms(22), lambda: self._subir_dano(canvas, item, etapa + 1))

    def _atualizar_retrato_inimigo(self):
        nome = self.inimigo["nome"]
        self.painel_inimigo["titulo"].configure(text=nome)
        path_imagem = self.caminhos_retratos.get(nome)
        c = self.painel_inimigo["canvas"]
        c.delete("all")
        try:
            img = self._carregar_imagem(path_imagem) if path_imagem else None
            if img:
                c.create_image(165, 195, image=img, anchor="center", tags=("retrato",))
                c.image = img
            else:
                c.create_text(165, 195, text=f"Imagem nao encontrada:\n{path_imagem.name if path_imagem else '—'}", fill="#888888")
        except Exception:
            c.create_text(165, 195, text="Erro ao carregar", fill="#888888")

    def _reiniciar_combate(self):
        if hasattr(self, "inimigo_selecionado") and not self.modo_campanha:
            self.inimigo_nome = self.inimigo_selecionado.get()

        self.mago = criar_elarion(self.dificuldade)
        self.inimigo, self.ataques_inimigo = criar_inimigo(self.inimigo_nome, self.dificuldade)

        for c in (self.mago, self.inimigo):
            c["_queimando_turnos"] = 0
            c["_veneno_turnos"] = 0
            c["_critico_ativo"] = False
            c["_falha_ativa"] = False
            c["_escudo_valor"] = 0

        self.pv_max = {self.mago["nome"]: self.mago["PV"], self.inimigo["nome"]: self.inimigo["PV"]}
        self.combate_encerrado = False
        self.stats = {
            "turnos": 0,
            "elarion": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
            "inimigo": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
        }

        self.painel_mago["dano_var"].set("Dano: 0")
        self.painel_inimigo["dano_var"].set("Dano: 0")
        self._atualizar_retrato_inimigo()
        self._atualizar_hud()
        self._atualizar_status_visual()
        self._atualizar_stats_label()
        self._set_botoes(True)
        self._animar_entrada_botoes()
        self._limpar_log()
        self._log(f"A batalha comecou! Elarion vs {self.inimigo['nome']}.")
        if self.modo_campanha:
            self._log(f"[Campanha] Etapa {self.campaign_stage + 1}/{len(CAMPANHA_ORDEM)}.")
        self._atualizar_turno_visual(self.mago["nome"])
        self._agendar_auto_se_necessario()

    def _agendar_auto_se_necessario(self):
        if self.auto_battle and not self.combate_encerrado:
            self.after(self._ms(500), lambda: self._turno_jogador(random.choice(self.ataques_mago)))

    def _limpar_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _fim_combate(self, vitoria: bool, titulo: str, detalhe: str):
        self.combate_encerrado = True
        self._set_botoes(False)
        if vitoria:
            _tentar_som("vitoria", self.sons)
        else:
            _tentar_som("derrota", self.sons)

        win = tk.Toplevel(self.master)
        win.title("Resultado")
        win.configure(bg=self.cor_fundo_janela)
        win.geometry("420x380")
        tk.Label(win, text=titulo, font=("Segoe UI Semibold", 16), fg=self.tema["accent"], bg=self.cor_fundo_janela).pack(pady=12)
        tk.Label(win, text=detalhe, font=("Segoe UI", 10), fg=self.tema["texto"], bg=self.cor_fundo_janela, justify="left").pack(padx=16)

        e = self.stats["elarion"]
        i = self.stats["inimigo"]
        resumo = (
            f"Turnos: {self.stats['turnos']}\n"
            f"Elarion — dano causado: {e['dano_causado']} | recebido: {e['dano_recebido']} | crit: {e['criticos']}\n"
            f"{self.inimigo['nome']} — dano causado: {i['dano_causado']} | recebido: {i['dano_recebido']}"
        )
        tk.Label(win, text=resumo, font=("Consolas", 9), fg=self.tema["stats"], bg=self.cor_fundo_janela, justify="left").pack(padx=16, pady=8)

        tk.Button(win, text="Fechar", command=win.destroy, bg=self.tema["accent"], fg="#08111F", padx=16, pady=6, bd=0).pack(pady=12)

    def _proxima_campanha_ou_fim(self, vitoria_elarion: bool):
        if not vitoria_elarion:
            self._fim_combate(False, "Derrota", "Elarion foi derrotado.")
            return
        if not self.modo_campanha:
            self._fim_combate(True, "Vitoria!", f"{self.inimigo['nome']} foi derrotado.")
            return

        self.campaign_stage += 1
        if self.campaign_stage >= len(CAMPANHA_ORDEM):
            self._fim_combate(True, "Campanha concluida!", "Voce venceu Goblin, Aranha e Bugbear!")
            return

        cura = int((self.mago["PV_max"] - self.mago["PV"]) * RECUPERACAO_ENTRE_LUTAS)
        self.mago["PV"] = min(self.mago["PV_max"], self.mago["PV"] + max(0, cura))
        self.mago["_queimando_turnos"] = 0
        self.mago["_veneno_turnos"] = 0
        self._log(f"[Campanha] Recuperacao: +{cura} PV antes da proxima luta.")

        self.inimigo_nome = CAMPANHA_ORDEM[self.campaign_stage]
        self.inimigo, self.ataques_inimigo = criar_inimigo(self.inimigo_nome, self.dificuldade)
        self.inimigo["_queimando_turnos"] = 0
        self.inimigo["_veneno_turnos"] = 0
        self.inimigo["_escudo_valor"] = 0
        self.pv_max[self.inimigo["nome"]] = self.inimigo["PV"]
        self.pv_max[self.mago["nome"]] = self.mago["PV_max"]

        self.combate_encerrado = False
        self.stats = {
            "turnos": 0,
            "elarion": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
            "inimigo": {"acertos": 0, "erros": 0, "criticos": 0, "dano_causado": 0, "dano_recebido": 0},
        }
        self._atualizar_retrato_inimigo()
        self._atualizar_hud()
        self._atualizar_stats_label()
        self._set_botoes(True)
        self._log(f"\n--- Proxima luta: {self.inimigo['nome']} ---\n")
        self._log(f"[Campanha] Etapa {self.campaign_stage + 1}/{len(CAMPANHA_ORDEM)}.")
        self._atualizar_turno_visual(self.mago["nome"])
        self._agendar_auto_se_necessario()

    def _turno_jogador(self, ataque):
        if self.combate_encerrado:
            return
        self.stats["turnos"] += 1
        self._atualizar_stats_label()
        self._atualizar_turno_visual(self.mago["nome"])
        self._aplicar_queimadura_inicio_turno(self.mago, self.painel_mago)
        self._aplicar_veneno_inicio_turno(self.mago, self.painel_mago)
        if self.mago["PV"] <= 0:
            self._log(f"[Derrota] Elarion sucumbiu aos efeitos!")
            self._proxima_campanha_ou_fim(False)
            return

        self._set_botoes(False)

        if ataque.tipo_efeito in ("cura", "buff_escudo"):
            alvo_exec = self.mago
        else:
            alvo_exec = self.inimigo

        self._executar_ataque(self.mago, alvo_exec, ataque)

        if self.inimigo["PV"] <= 0:
            self._log(f"[Vitoria] {self.inimigo['nome']} foi derrotado!")
            self._proxima_campanha_ou_fim(True)
            return

        self.after(self._ms(480), self._turno_inimigo)

    def _turno_inimigo(self):
        if self.combate_encerrado:
            return
        self._atualizar_turno_visual(self.inimigo["nome"])
        self._aplicar_queimadura_inicio_turno(self.inimigo, self.painel_inimigo)
        self._aplicar_veneno_inicio_turno(self.inimigo, self.painel_inimigo)
        if self.inimigo["PV"] <= 0:
            self._proxima_campanha_ou_fim(True)
            return

        ataque = random.choice(self.ataques_inimigo)
        self._executar_ataque(self.inimigo, self.mago, ataque)
        if self.mago["PV"] <= 0:
            self._log(f"[Derrota] Elarion foi derrotado!")
            self._proxima_campanha_ou_fim(False)
            return

        self._atualizar_turno_visual(self.mago["nome"])
        self._set_botoes(True)

        if self.auto_battle:
            self.after(self._ms(400), lambda: self._turno_jogador(random.choice(self.ataques_mago)))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Combate RPG")
    root.geometry("1240x780")

    def start(cfg):
        for w in root.winfo_children():
            w.destroy()
        HudCombate(root, cfg)

    MenuInicial(root, start)
    root.mainloop()
