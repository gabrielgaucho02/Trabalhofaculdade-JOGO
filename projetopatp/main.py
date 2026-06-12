import pygame
import os
from sprites import Personagem, Labirinto
from mapas import NIVEIS
from constantes import *

#inicio
pygame.init()

tela_jogo = pygame.Surface((LARGURA, ALTURA))
tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE)
pygame.display.set_caption("Em Busca da Virgínia")

tela_cheia = False

def alternar_tela_cheia():
    global tela, tela_cheia
    tela_cheia = not tela_cheia
    if tela_cheia:
        tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE)

fonte         = pygame.font.SysFont("Impact", 30)
fonte_grande  = pygame.font.SysFont("Impact", 64)
fonte_media   = pygame.font.SysFont("Impact", 40)
fonte_pequena = pygame.font.SysFont("Impact", 24)

estado = 'inicio'

#mensagem ao subir de nível
msg_nivel  = ""
msg_nivel_timer  = 0
MSG_NIVEL_DURACAO = 2000  # ms

#reset
def resetar_jogo():
    global nivel_atual, mensagem, cor_msg
    global tempo_limite, tempo_restante, tempo_inicial
    global lab, ze_felipe, vini_jr, virginia, todos_sprites
    global msg_nivel, msg_nivel_timer

    nivel_atual = 1
    mensagem  = ""
    cor_msg  = BRANCO
    tempo_limite = TEMPO_BASE
    tempo_restante = TEMPO_BASE
    tempo_inicial = pygame.time.get_ticks()
    msg_nivel = ""
    msg_nivel_timer = 0

    lab = Labirinto(NIVEIS[nivel_atual], AMARELO)
    ze_felipe = Personagem(os.path.join('assets', 'zefelipe.png'), *POS_ZE, VEL_ZE)
    vini_jr = Personagem(os.path.join('assets', 'vinijr.png'), *POS_VINI, VEL_VINI[1])
    virginia = Personagem(os.path.join('assets', 'virginia.png'), *POS_VI)

    todos_sprites = pygame.sprite.Group()
    todos_sprites.add(ze_felipe, vini_jr, virginia)

resetar_jogo()

teclas_ze = {'cima': pygame.K_w,  'baixo': pygame.K_s,    'esquerda': pygame.K_a, 'direita': pygame.K_d}
teclas_vini = {'cima': pygame.K_UP, 'baixo': pygame.K_DOWN, 'esquerda': pygame.K_LEFT, 'direita': pygame.K_RIGHT}

clock = pygame.time.Clock()
rodando = True

#funções de desenho

def desenhar_fundo():
    tela_jogo.fill(PRETO)
    for y in range(0, 640, 80):
        pygame.draw.rect(tela_jogo, (0, 25, 8), (0, y, LARGURA, 40))

def desenhar_hud():
    """HUD com barra de tempo visual."""
    pygame.draw.rect(tela_jogo, VERDE_ESCURO, (0, 640, LARGURA, 60))
    pygame.draw.line(tela_jogo, AMARELO, (0, 640), (LARGURA, 640), 2)

    #texto tempo e nível
    txt_tempo = fonte.render(f"Tempo: {tempo_restante}s", True, AMARELO)
    txt_fase  = fonte.render(f"Nível: {nivel_atual} / 3", True, AMARELO)
    tela_jogo.blit(txt_tempo, (30, 655))
    tela_jogo.blit(txt_fase,  (LARGURA - 170, 655))

    #barra de tempo visual — centralizada no HUD
    barra_largura_total = 300
    barra_x = (LARGURA - barra_largura_total) // 2
    barra_y = 653
    barra_h = 14

    #fundo da barra
    pygame.draw.rect(tela_jogo, CINZA, (barra_x, barra_y, barra_largura_total, barra_h), border_radius=7)

    #preenchimento proporcional ao tempo restante
    proporcao = tempo_restante / tempo_limite
    barra_atual = int(barra_largura_total * proporcao)

    #cor muda conforme o tempo: verde → amarelo → vermelho
    if proporcao > 0.5:
        cor_barra = VERDE_NEON
    elif proporcao > 0.25:
        cor_barra = AMARELO
    else:
        cor_barra = VERMELHO

    if barra_atual > 0:
        pygame.draw.rect(tela_jogo, cor_barra, (barra_x, barra_y, barra_atual, barra_h), border_radius=7)

    #borda da barra
    pygame.draw.rect(tela_jogo, BRANCO, (barra_x, barra_y, barra_largura_total, barra_h), 1, border_radius=7)

def desenhar_indicador_nivel():
    """Bolinhas indicando o nível atual no canto superior direito."""
    for i in range(1, 4):
        cx = LARGURA - 30 - (3 - i) * 22
        cy = 18
        cor = AMARELO if i <= nivel_atual else CINZA
        pygame.draw.circle(tela_jogo, cor, (cx, cy), 8)
        pygame.draw.circle(tela_jogo, BRANCO, (cx, cy), 8, 1)

def desenhar_msg_nivel():
    """Mensagem temporária ao subir de nível."""
    if msg_nivel and pygame.time.get_ticks() < msg_nivel_timer:
        surf = fonte_media.render(msg_nivel, True, AMARELO)
        rect = surf.get_rect(center=(LARGURA // 2, 320))
        #fundo semitransparente
        bg = pygame.Surface((rect.width + 40, rect.height + 16), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 180))
        tela_jogo.blit(bg, (rect.x - 20, rect.y - 8))
        tela_jogo.blit(surf, rect)

def desenhar_tela_inicio():
    desenhar_fundo()
    titulo = fonte_grande.render("EM BUSCA DA VIRGÍNIA", True, AMARELO)
    tela_jogo.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 200)))
    pygame.draw.line(tela_jogo, VERDE_NEON, (100, 255), (LARGURA - 100, 255), 2)
    sub = fonte_media.render("Pressione ENTER para jogar", True, BRANCO)
    tela_jogo.blit(sub, sub.get_rect(center=(LARGURA // 2, 310)))
    ctrl1 = fonte_pequena.render("Zé Felipe  —  W  A  S  D", True, VERDE_NEON)
    ctrl2 = fonte_pequena.render("Vini Jr    —  ↑  ↓  ←  →", True, VERDE_NEON)
    tela_jogo.blit(ctrl1, ctrl1.get_rect(center=(LARGURA // 2, 400)))
    tela_jogo.blit(ctrl2, ctrl2.get_rect(center=(LARGURA // 2, 432)))
    dica_f11 = fonte_pequena.render("F11 — Tela Cheia", True, CINZA)
    tela_jogo.blit(dica_f11, dica_f11.get_rect(center=(LARGURA // 2, 490)))
    rodape = fonte_pequena.render("Copa + Sertanejo", True, CINZA)
    tela_jogo.blit(rodape, rodape.get_rect(center=(LARGURA // 2, 560)))

def desenhar_tela_fim():
    desenhar_fundo()
    lab.desenhar(tela_jogo)
    todos_sprites.draw(tela_jogo)
    desenhar_hud()
    overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    tela_jogo.blit(overlay, (0, 0))
    img_msg  = fonte_grande.render(mensagem, True, cor_msg)
    rect_msg = img_msg.get_rect(center=(LARGURA // 2, ALTURA // 2 - 40))
    tela_jogo.blit(img_msg, rect_msg)
    pygame.draw.line(tela_jogo, cor_msg, (150, ALTURA // 2), (LARGURA - 150, ALTURA // 2), 1)
    reinicia = fonte_media.render("R  —  Reiniciar", True, BRANCO)
    tela_jogo.blit(reinicia, reinicia.get_rect(center=(LARGURA // 2, ALTURA // 2 + 50)))
    dica_f11 = fonte_pequena.render("F11 — Alternar Tela Cheia", True, CINZA)
    tela_jogo.blit(dica_f11, dica_f11.get_rect(center=(LARGURA // 2, ALTURA // 2 + 110)))

#loop principal
while rodando:
    clock.tick(FPS)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_F11:
                alternar_tela_cheia()
            if estado == 'inicio' and evento.key == pygame.K_RETURN:
                estado = 'jogando'
                tempo_inicial = pygame.time.get_ticks()
            if estado == 'fim' and evento.key == pygame.K_r:
                resetar_jogo()
                estado = 'jogando'
                tempo_inicial = pygame.time.get_ticks()

    #tela de inicio

    if estado == 'inicio':
        desenhar_tela_inicio()

    #jogando
    elif estado == 'jogando':
        passado = (pygame.time.get_ticks() - tempo_inicial) // 1000
        tempo_restante = max(0, tempo_limite - passado)

        if tempo_restante == 0:
            mensagem, cor_msg = "TEMPO ESGOTADO!", VERMELHO
            estado = 'fim'

        keys = pygame.key.get_pressed()
        ze_felipe.mover(keys, teclas_ze, lab.matriz)
        vini_jr.mover(  keys, teclas_vini, lab.matriz)

        if ze_felipe.rect.colliderect(vini_jr.rect):
            mensagem, cor_msg = "PERDEU O BODYSPLASH!", VERMELHO
            estado = 'fim'

        if ze_felipe.rect.colliderect(virginia.rect):
            if nivel_atual < 3:
                nivel_atual += 1
                lab = Labirinto(NIVEIS[nivel_atual], AMARELO)
                ze_felipe.rect.topleft = POS_ZE
                vini_jr.rect.topleft = POS_VINI
                vini_jr.velocidade = VEL_VINI[nivel_atual]  #vini Jr fica mais rápido
                virginia.rect.topleft = POS_VI
                tempo_limite += BONUS_TEMPO

                #mensagem na subida do nivel
                msg_nivel = f"NÍVEL {nivel_atual}!  Vini Jr ficou mais rápido!"
                msg_nivel_timer = pygame.time.get_ticks() + MSG_NIVEL_DURACAO
            else:
                mensagem, cor_msg = "REI DA JEQUITI!", AMARELO
                estado = 'fim'

        desenhar_fundo()
        lab.desenhar(tela_jogo)
        todos_sprites.draw(tela_jogo)
        desenhar_indicador_nivel()
        desenhar_hud()
        desenhar_msg_nivel()

    #final

    elif estado == 'fim':
        desenhar_tela_fim()

    #escala para a janela real mantendo proporção
    tamanho_real = tela.get_size()
    escala_x = tamanho_real[0] / LARGURA
    escala_y = tamanho_real[1] / ALTURA
    escala = min(escala_x, escala_y)

    novo_w = int(LARGURA * escala)
    novo_h = int(ALTURA  * escala)
    offset_x = (tamanho_real[0] - novo_w) // 2
    offset_y = (tamanho_real[1] - novo_h) // 2

    jogo_escalado = pygame.transform.scale(tela_jogo, (novo_w, novo_h))
    tela.fill((0, 0, 0))
    tela.blit(jogo_escalado, (offset_x, offset_y))

    pygame.display.flip()

pygame.quit()