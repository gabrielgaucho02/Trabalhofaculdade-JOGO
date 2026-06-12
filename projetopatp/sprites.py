#sprites.py
import pygame


class Personagem(pygame.sprite.Sprite):
    def __init__(self, imagem_path, x, y, velocidade=4):
        super().__init__()
        img = pygame.image.load(imagem_path)
        self.image      = pygame.transform.scale(img, (40, 40))
        self.rect       = self.image.get_rect(topleft=(x, y))
        self.velocidade = velocidade

    def mover(self, teclas, controles, labirinto):
        #eixo X
        nx = self.rect.x
        if teclas[controles['esquerda']]: nx -= self.velocidade
        if teclas[controles['direita']]:  nx += self.velocidade

        if self.pode_mudar_para(nx, self.rect.y, labirinto):
            self.rect.x = nx
        else:
            alinhado = round(self.rect.x / 40) * 40
            if self.pode_mudar_para(alinhado, self.rect.y, labirinto):
                self.rect.x = alinhado

        #eixo Y
        ny = self.rect.y
        if teclas[controles['cima']]:  ny -= self.velocidade
        if teclas[controles['baixo']]: ny += self.velocidade

        if self.pode_mudar_para(self.rect.x, ny, labirinto):
            self.rect.y = ny
        else:
            # Tenta alinhar ao grid para não ficar preso
            alinhado = round(self.rect.y / 40) * 40
            if self.pode_mudar_para(self.rect.x, alinhado, labirinto):
                self.rect.y = alinhado

    def pode_mudar_para(self, nx, ny, matriz):
        for ox in [0, 39]:
            for oy in [0, 39]:
                col = (nx + ox) // 40
                lin = (ny + oy) // 40
                if 0 <= lin < len(matriz) and 0 <= col < len(matriz[0]):
                    if matriz[lin][col] == 1:
                        return False
                else:
                    return False
        return True


class Labirinto:
    def __init__(self, matriz, cor):
        self.matriz = matriz
        self.cor    = cor

    def desenhar(self, tela):
        from constantes import VERDE_PAREDE, AMARELO, VERDE_NEON

        for l_idx, linha in enumerate(self.matriz):
            for c_idx, item in enumerate(linha):
                if item == 1:
                    x = c_idx * 40
                    y = l_idx * 40
                    pygame.draw.rect(tela, VERDE_PAREDE, (x, y, 40, 40), border_radius=4)
                    pygame.draw.rect(tela, AMARELO,      (x, y, 40, 40), 2, border_radius=4)
                    pygame.draw.rect(tela, VERDE_NEON,   (x + 4, y + 4, 32, 32), 1, border_radius=3)