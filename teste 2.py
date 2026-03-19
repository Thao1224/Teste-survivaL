import tkinter as tk
import math
import random
import time

class ZSurvivalPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Z-Survival: Evolução de Fases")
        self.largura, self.altura = 900, 900
        self.root.geometry(f"{self.largura}x{self.altura}")
        self.root.resizable(False, False)
        
        self.canvas = tk.Canvas(root, width=self.largura, height=self.altura, bg="#050505", highlightthickness=0)
        self.canvas.pack()

        # --- PROGRESSÃO PERMANENTE ---
        self.creditos = 0
        self.fase_atual = 1
        self.fase_maxima_liberada = 1
        self.arma_equipada = "PISTOLA"
        
        # Arsenal Desbloqueado
        self.armas_liberadas = {"PISTOLA": True, "SHOTGUN": False, "UZI": False}
        
        # Upgrades (Resetam por fase)
        self.lvl_dano = 0
        self.lvl_alcance = 0
        self.lvl_dash = 1
        self.max_lvl = 3
        
        self.estado = "MENU" 
        self.teclas = {}
        self.zumbis = []
        self.balas = []
        
        root.bind("<KeyPress>", self.pressionar)
        root.bind("<KeyRelease>", self.soltar)
        
        self.exibir_menu_principal()
        self.game_loop()
        self.agendar_spawn()

    def limpar_tela(self):
        self.canvas.delete("all")

    def reset_upgrades(self):
        self.lvl_dano = 0
        self.lvl_alcance = 0
        self.lvl_dash = 1

    def exibir_menu_principal(self):
        self.estado = "MENU"
        self.limpar_tela()
        self.zumbis = []
        self.balas = []
        
        self.canvas.create_text(450, 150, text="Z-SURVIVAL", fill="#8b0000", font=("Courier", 70, "bold"))
        self.canvas.create_text(450, 220, text=f"CRÉDITOS: {self.creditos} | ARMA: {self.arma_equipada}", fill="#ffd700", font=("Courier", 16, "bold"))
        
        # Seleção de Fases
        self.canvas.create_text(450, 280, text="SELECIONE A FASE:", fill="white", font=("Courier", 14))
        for i in range(1, 4):
            x_pos = 300 + (i-1) * 150
            cor = "#1a321a" if i <= self.fase_maxima_liberada else "#222"
            borda = "#00FF00" if i == self.fase_atual else "#444"
            
            tag = f"fase_{i}"
            self.canvas.create_rectangle(x_pos-40, 310, x_pos+40, 360, fill=cor, outline=borda, width=2, tags=tag)
            self.canvas.create_text(x_pos, 335, text=f"F{i}", fill="white", font=("Courier", 16, "bold"), tags=tag)
            
            if i <= self.fase_maxima_liberada:
                self.canvas.tag_bind(tag, "<Button-1>", lambda e, f=i: self.selecionar_fase(f))

        # Botão Jogar
        self.canvas.create_rectangle(350, 420, 550, 480, fill="#1a321a", outline="#00FF00", width=2, tags="btn_jogar")
        self.canvas.create_text(450, 450, text="INICIAR ONDA", fill="white", font=("Courier", 16, "bold"), tags="btn_jogar")
        
        # Botão Arsenal
        self.canvas.create_rectangle(350, 500, 550, 560, fill="#1a1a32", outline="#5555ff", width=2, tags="btn_loja")
        self.canvas.create_text(450, 530, text="LOJA & UPGRADES", fill="white", font=("Courier", 14, "bold"), tags="btn_loja")
        
        self.canvas.tag_bind("btn_jogar", "<Button-1>", lambda e: self.iniciar_jogo())
        self.canvas.tag_bind("btn_loja", "<Button-1>", lambda e: self.exibir_loja())

    def selecionar_fase(self, f):
        if f != self.fase_atual:
            self.fase_atual = f
            self.reset_upgrades() 
            self.exibir_menu_principal()

    def exibir_loja(self, vitoria=False):
        self.estado = "LOJA"
        self.limpar_tela()
        self.canvas.create_text(450, 60, text="ARSENAL & UPGRADES", fill="#5555ff", font=("Courier", 35, "bold"))
        self.canvas.create_text(450, 110, text=f"CRÉDITOS: {self.creditos} | FASE ATUAL: {self.fase_atual}", fill="#ffd700", font=("Courier", 14))

        y_arma = 180
        if self.fase_maxima_liberada >= 2:
            if not self.armas_liberadas["SHOTGUN"]:
                self.desenhar_botao_compra(450, y_arma, "COMPRAR SHOTGUN (30 CR)", 30, "SHOTGUN")
            else:
                self.desenhar_botao_equip(450, y_arma, "SHOTGUN")
        y_arma += 60
        if self.fase_maxima_liberada >= 3:
            if not self.armas_liberadas["UZI"]:
                self.desenhar_botao_compra(450, y_arma, "COMPRAR UZI (50 CR)", 50, "UZI")
            else:
                self.desenhar_botao_equip(450, y_arma, "UZI")
        
        upgrades = [("DANO", self.lvl_dano, "dano", 400), ("ALCANCE", self.lvl_alcance, "alcance", 470), ("DASH CD", self.lvl_dash, "dash", 540)]
        for nome, lvl, tipo, y in upgrades:
            custo = 20 * (2 ** (lvl if tipo != "dash" else lvl-1))
            self.canvas.create_text(250, y, text=f"{nome} LVL {lvl}", fill="white", font=("Courier", 14), anchor="w")
            if lvl < self.max_lvl:
                tag = f"up_{tipo}"
                self.canvas.create_rectangle(550, y-20, 750, y+20, fill="#1a321a" if self.creditos >= custo else "#331a1a", outline="white", tags=tag)
                self.canvas.create_text(650, y, text=f"UP: {custo}", fill="white", font=("Courier", 11, "bold"), tags=tag)
                self.canvas.tag_bind(tag, "<Button-1>", lambda e, t=tipo, c=custo: self.comprar_upgrade(t, c))

        self.canvas.create_rectangle(350, 700, 550, 750, fill="#222", outline="white", tags="voltar")
        self.canvas.create_text(450, 725, text="VOLTAR", fill="white", font=("Courier", 14, "bold"), tags="voltar")
        self.canvas.tag_bind("voltar", "<Button-1>", lambda e: self.exibir_menu_principal())

    def desenhar_botao_compra(self, x, y, txt, custo, arma):
        cor = "#1a321a" if self.creditos >= custo else "#331a1a"
        tag = f"buy_{arma}"
        self.canvas.create_rectangle(x-150, y-20, x+150, y+20, fill=cor, outline="white", tags=tag)
        self.canvas.create_text(x, y, text=txt, fill="white", font=("Courier", 10, "bold"), tags=tag)
        self.canvas.tag_bind(tag, "<Button-1>", lambda e: self.comprar_arma(arma, custo))

    def desenhar_botao_equip(self, x, y, arma):
        cor = "#1a1a32" if self.arma_equipada != arma else "#004400"
        tag = f"eq_{arma}"
        self.canvas.create_rectangle(x-150, y-20, x+150, y+20, fill=cor, outline="white", tags=tag)
        txt = f"EQUIPAR {arma}" if self.arma_equipada != arma else f"{arma} ATIVA"
        self.canvas.create_text(x, y, text=txt, fill="white", font=("Courier", 10, "bold"), tags=tag)
        self.canvas.tag_bind(tag, "<Button-1>", lambda e: self.equipar_arma(arma))

    def comprar_arma(self, arma, custo):
        if self.creditos >= custo:
            self.creditos -= custo
            self.armas_liberadas[arma] = True
            self.arma_equipada = arma
            self.exibir_loja()

    def equipar_arma(self, arma):
        self.arma_equipada = arma
        self.exibir_loja()

    def comprar_upgrade(self, tipo, custo):
        if self.creditos >= custo:
            self.creditos -= custo
            if tipo == "dano": self.lvl_dano += 1
            elif tipo == "alcance": self.lvl_alcance += 1
            elif tipo == "dash": self.lvl_dash += 1
            self.exibir_loja()

    def iniciar_jogo(self):
        self.limpar_tela()
        self.abates, self.vida = 0, 100
        self.pos_player = [450, 450]
        self.ultimo_tiro, self.ultimo_dash = 0, 0
        self.zumbis, self.balas = [], []
        
        if self.fase_atual == 1:
            self.zumbi_hp_base = 6
            self.max_zumbis_tela = 22
        elif self.fase_atual == 2:
            self.zumbi_hp_base = 9
            self.max_zumbis_tela = 26
        else: 
            self.zumbi_hp_base = 15
            self.max_zumbis_tela = 35

        if self.arma_equipada == "UZI":
            self.dano_proj, self.alcance_tiro, self.fire_rate = 1.8 + (self.lvl_dano), 140 + (self.lvl_alcance * 20), 0.15
        elif self.arma_equipada == "SHOTGUN":
            self.dano_proj, self.alcance_tiro, self.fire_rate = 3.5 + (self.lvl_dano * 2), 70 + (self.lvl_alcance * 15), 1.1
        else: 
            self.dano_proj, self.alcance_tiro, self.fire_rate = 2.5 + (self.lvl_dano * 1.5), 90 + (self.lvl_alcance * 25), 0.7
        
        self.cd_dash = 0.8 - (self.lvl_dash * 0.08)
        self.setup_ui()
        self.estado = "JOGANDO"

    def setup_ui(self):
        self.player_sprite = self.canvas.create_rectangle(0, 0, 20, 20, fill="#00AAFF", outline="white")
        self.circulo_alcance = self.canvas.create_oval(0,0,0,0, outline="#333", dash=(4,4))
        self.canvas.create_rectangle(0, 820, 900, 900, fill="#111", outline="#333")
        self.txt_info = self.canvas.create_text(200, 860, text=f"FASE {self.fase_atual} | KILLS: {self.abates}/30", fill="white", font=("Courier", 12, "bold"))
        self.txt_vida = self.canvas.create_text(500, 860, text=f"HP: {int(self.vida)}%", fill="#8b0000", font=("Courier", 14, "bold"))

    def exibir_pause(self):
        self.estado = "PAUSE"
        self.canvas.create_rectangle(0, 0, 900, 900, fill="black", stipple="gray50", tags="ui_p")
        self.canvas.create_text(450, 400, text="PAUSADO", fill="white", font=("Courier", 40, "bold"), tags="ui_p")
        
        # Botão Menu no Pause
        self.canvas.create_rectangle(375, 450, 525, 490, fill="#333", outline="white", tags="btn_menu_p")
        self.canvas.create_text(450, 470, text="MENU", fill="white", font=("Courier", 12), tags="btn_menu_p")
        self.canvas.tag_bind("btn_menu_p", "<Button-1>", lambda e: self.exibir_menu_principal())

    def retomar_jogo(self):
        self.canvas.delete("ui_p")
        self.canvas.delete("btn_menu_p")
        self.estado = "JOGANDO"

    def pressionar(self, e): 
        k = e.keysym.lower()
        self.teclas[k] = True
        if k in ("p", "escape"):
            if self.estado == "JOGANDO": self.exibir_pause()
            elif self.estado == "PAUSE": self.retomar_jogo()

    def soltar(self, e): self.teclas[e.keysym.lower()] = False

    def executar_dash(self):
        agora = time.time()
        if agora - self.ultimo_dash >= self.cd_dash:
            dx, dy = 0, 0
            if self.teclas.get('w'): dy -= 1
            if self.teclas.get('s'): dy += 1
            if self.teclas.get('a'): dx -= 1
            if self.teclas.get('d'): dx += 1
            if dx == 0 and dy == 0: dy = -1
            mag = math.hypot(dx, dy)
            self.pos_player[0] += (dx/mag) * 125
            self.pos_player[1] += (dy/mag) * 125
            self.ultimo_dash = agora

    def agendar_spawn(self):
        if self.estado == "JOGANDO" and len(self.zumbis) < self.max_zumbis_tela:
            p = random.choice([(random.randint(0,900), -40), (-40, random.randint(0,820)), (940, random.randint(0,820))])
            cor_z = "#1a321a" if self.fase_atual == 1 else ("#32321a" if self.fase_atual == 2 else "#321a1a")
            zid = self.canvas.create_rectangle(0, 0, 24, 24, fill=cor_z, outline="white")
            self.zumbis.append({'id': zid, 'x': p[0], 'y': p[1], 'hp': self.zumbi_hp_base})
        self.root.after(random.randint(300, 700), self.agendar_spawn)

    def game_loop(self):
        if self.estado == "JOGANDO":
            if self.teclas.get('space'): self.executar_dash()
            v = 5
            if self.teclas.get('w'): self.pos_player[1] -= v
            if self.teclas.get('s'): self.pos_player[1] += v
            if self.teclas.get('a'): self.pos_player[0] -= v
            if self.teclas.get('d'): self.pos_player[0] += v
            
            self.pos_player[0] = max(15, min(885, self.pos_player[0]))
            self.pos_player[1] = max(15, min(805, self.pos_player[1]))

            self.canvas.coords(self.player_sprite, self.pos_player[0]-10, self.pos_player[1]-10, self.pos_player[0]+10, self.pos_player[1]+10)
            self.canvas.coords(self.circulo_alcance, self.pos_player[0]-self.alcance_tiro, self.pos_player[1]-self.alcance_tiro, 
                               self.pos_player[0]+self.alcance_tiro, self.pos_player[1]+self.alcance_tiro)

            agora = time.time()
            for i, z in enumerate(self.zumbis[:]):
                for outro in self.zumbis:
                    if z != outro:
                        dist_z = math.hypot(z['x']-outro['x'], z['y']-outro['y'])
                        if dist_z < 25: 
                            ang_sep = math.atan2(z['y']-outro['y'], z['x']-outro['x'])
                            z['x'] += math.cos(ang_sep) * 2
                            z['y'] += math.sin(ang_sep) * 2

                dx, dy = self.pos_player[0] - z['x'], self.pos_player[1] - z['y']
                dist = math.hypot(dx, dy)
                z['x'] += (dx/(dist+1)) * 3; z['y'] += (dy/(dist+1)) * 3
                self.canvas.coords(z['id'], z['x']-12, z['y']-12, z['x']+12, z['y']+12)

                if dist < 22:
                    self.vida -= 0.8
                    self.canvas.itemconfig(self.txt_vida, text=f"HP: {int(self.vida)}%")

                for b in self.balas[:]:
                    if math.hypot(b['x']-z['x'], b['y']-z['y']) < 25:
                        z['hp'] -= self.dano_proj
                        if b in self.balas: self.canvas.delete(b['id']); self.balas.remove(b)
                        if z['hp'] <= 0:
                            self.abates += 1
                            self.canvas.delete(z['id']); self.zumbis.remove(z)
                            self.canvas.itemconfig(self.txt_info, text=f"FASE {self.fase_atual} | KILLS: {self.abates}/30")
                        break

            if agora - self.ultimo_tiro >= self.fire_rate and self.zumbis:
                z_in = [z for z in self.zumbis if math.hypot(z['x']-self.pos_player[0], z['y']-self.pos_player[1]) <= self.alcance_tiro]
                if z_in:
                    prox = min(z_in, key=lambda z: math.hypot(z['x']-self.pos_player[0], z['y']-self.pos_player[1]))
                    base_ang = math.atan2(prox['y']-self.pos_player[1], prox['x']-self.pos_player[0])
                    angs = [base_ang-0.3, base_ang, base_ang+0.3] if self.arma_equipada == "SHOTGUN" else [base_ang]
                    for a in angs:
                        bid = self.canvas.create_oval(0,0,8,8, fill="#ffdd00", outline="")
                        self.balas.append({'id': bid, 'x': self.pos_player[0], 'y': self.pos_player[1], 'vx': math.cos(a)*28, 'vy': math.sin(a)*28})
                    self.ultimo_tiro = agora

            for b in self.balas[:]:
                b['x'] += b['vx']; b['y'] += b['vy']
                self.canvas.coords(b['id'], b['x']-3, b['y']-3, b['x']+3, b['y']+3)
                if math.hypot(b['x']-self.pos_player[0], b['y']-self.pos_player[1]) > self.alcance_tiro + 20:
                    self.canvas.delete(b['id']); self.balas.remove(b)

            if self.abates >= 30:
                self.creditos += 40
                if self.fase_atual == self.fase_maxima_liberada and self.fase_maxima_liberada < 3:
                    self.fase_maxima_liberada += 1
                self.exibir_lo_vitoria()

            elif self.vida <= 0:
                self.exibir_game_over()

        self.root.after(30, self.game_loop)

    def exibir_lo_vitoria(self):
        self.estado = "VITÓRIA"
        self.limpar_tela()
        self.canvas.create_text(450, 300, text=f"FASE {self.fase_atual} CONCLUÍDA!", fill="#00FF00", font=("Courier", 40, "bold"))
        self.canvas.create_text(450, 360, text="TELEPORTANDO PARA O ARSENAL...", fill="white", font=("Courier", 16))
        self.root.after(2000, lambda: self.exibir_loja(vitoria=True))

    def exibir_game_over(self):
        # Lógica de Recompensa Parcial
        ganho_parcial = self.abates // 2
        self.creditos += ganho_parcial
        
        self.estado = "FIM"
        self.limpar_tela()
        
        # UI de Morte
        self.canvas.create_text(450, 350, text="VOCÊ MORREU", fill="#8b0000", font=("Courier", 60, "bold"))
        self.canvas.create_text(450, 420, text=f"RECOMPENSA DE SOBREVIVÊNCIA: {ganho_parcial} CR", fill="#ffd700", font=("Courier", 18, "bold"))
        
        # Botão direto para o menu (remove o delay ou deixa o botão disponível)
        self.canvas.create_rectangle(350, 500, 550, 550, fill="#222", outline="white", tags="btn_morte_menu")
        self.canvas.create_text(450, 525, text="VOLTAR AO MENU", fill="white", font=("Courier", 14, "bold"), tags="btn_morte_menu")
        
        self.canvas.tag_bind("btn_morte_menu", "<Button-1>", lambda e: self.exibir_menu_principal())

if __name__ == "__main__":
    root = tk.Tk()
    app = ZSurvivalPro(root)
    root.mainloop()
