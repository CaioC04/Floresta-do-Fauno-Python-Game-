import pygame, sys
from settings import *
from level import Level


class Game:
    def __init__(self):
        # setup geral
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGTH))
        pygame.display.set_caption('A Floresta do Fauno')
        self.clock = pygame.time.Clock()

        # carregar imagens 
        self.menu_image = pygame.image.load('graphics/menufloresta.png').convert()
        self.menu_image = pygame.transform.scale(self.menu_image, (WIDTH, HEIGTH))
    
        # botao jogar e sair
        self.play_button = pygame.Rect(460, 500, 140, 140)  # Exemplo: x=500, y=300, largura=200, altura=50
        self.quit_button = pygame.Rect(680, 500, 140, 140)  # Exemplo: x=500, y=400, largura=200, altura=50

        # Som
        self.main_sound = pygame.mixer.Sound('som/main.ogg')
        self.main_sound.set_volume(0.5)

        # Level
        self.level = Level()

    def display_menu(self):
        # Tela do menu
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Botão esquerdo do mouse
                        if self.play_button.collidepoint(event.pos):  # Verifica se clicou no botão "Jogar"
                            return
                        if self.quit_button.collidepoint(event.pos):  # Verifica se clicou no botão "Sair"
                            pygame.quit()
                            sys.exit()
            
            # Exibe a imagem do menu
            self.screen.blit(self.menu_image, (0, 0))

            #ajuste botoes
            #pygame.draw.rect(self.screen, (255, 0, 0), self.play_button, 2)  # Contorno do botão "Jogar"
            #pygame.draw.rect(self.screen, (255, 0, 0), self.quit_button, 2)  # Contorno do botão "Sair"

            pygame.display.update()
            self.clock.tick(FPS)

    def run(self):
        # Exibe o menu antes de iniciar o jogo
        self.display_menu()

        # Inicia a música após sair do menu
        self.main_sound.play(loops=-1)

        # Loop principal do jogo
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m:
                        self.level.toggle_menu()

            self.screen.fill(WATER_COLOR)
            self.level.run()
            pygame.display.update()
            self.clock.tick(FPS)

if __name__ == '__main__':
    game = Game()
    game.run()
