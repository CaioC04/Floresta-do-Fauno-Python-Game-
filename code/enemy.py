import pygame
from settings import *
from entity import Entity
from support import *
import random
class Enemy(Entity):
	def __init__(self,monster_name,pos,groups,obstacle_sprites,damage_player,trigger_death_particles,add_exp):

		# general setup
		super().__init__(groups)
		self.sprite_type = 'enemy'

		# graphics setup
		self.import_graphics(monster_name)
		self.status = 'idle'
		self.image = self.animations[self.status][self.frame_index]

		# movement
		self.rect = self.image.get_rect(topleft = pos)
		self.hitbox = self.rect.inflate(0,-10)
		self.obstacle_sprites = obstacle_sprites

		# stats
		self.monster_name = monster_name
		monster_info = monster_data[self.monster_name]
		self.health = monster_info['health']
		self.exp = monster_info['exp']
		self.speed = monster_info['speed']
		self.attack_damage = monster_info['damage']
		self.resistance = monster_info['resistance']
		self.attack_radius = monster_info['attack_radius']
		self.notice_radius = monster_info['notice_radius']
		self.attack_type = monster_info['attack_type']

		# player interaction
		self.can_attack = True
		self.attack_time = None
		self.attack_cooldown = 400
		self.damage_player = damage_player
		self.trigger_death_particles = trigger_death_particles
		self.add_exp = add_exp

		# invincibility timer
		self.vulnerable = True
		self.hit_time = None
		self.invincibility_duration = 300

		# sounds
		self.death_sound = pygame.mixer.Sound('som/death.wav')
		self.hit_sound = pygame.mixer.Sound('som/hit.wav')
		self.attack_sound = pygame.mixer.Sound(monster_info['attack_sound'])
		self.death_sound.set_volume(0.6)
		self.hit_sound.set_volume(0.6)
		self.attack_sound.set_volume(0.6)

	def import_graphics(self,name):
		self.animations = {'idle':[],'move':[],'attack':[]}
		main_path = f'graphics/monsters/{name}/'
		for animation in self.animations.keys():
			self.animations[animation] = import_folder(main_path + animation)

	def get_player_distance_direction(self,player):
		enemy_vec = pygame.math.Vector2(self.rect.center)
		player_vec = pygame.math.Vector2(player.rect.center)
		distance = (player_vec - enemy_vec).magnitude()

		if distance > 0:
			direction = (player_vec - enemy_vec).normalize()
		else:
			direction = pygame.math.Vector2()

		return (distance,direction)

	def get_status(self, player):
		distance = self.get_player_distance_direction(player)[0]

		if distance <= self.attack_radius and self.can_attack:
			if self.status != 'attack':
				self.frame_index = 0
			self.status = 'attack'
		elif distance <= self.notice_radius:
			self.status = 'move'	
		else:
			self.status = 'idle'

	def actions(self,player):
		if self.status == 'attack':
			self.attack_time = pygame.time.get_ticks()
			self.damage_player(self.attack_damage,self.attack_type)
			self.attack_sound.play()
		elif self.status == 'move':
			self.direction = self.get_player_distance_direction(player)[1]
		else:
			self.direction = pygame.math.Vector2()

	def animate(self):
		animation = self.animations[self.status]
		
		self.frame_index += self.animation_speed
		if self.frame_index >= len(animation):
			if self.status == 'attack':
				self.can_attack = False
			self.frame_index = 0

		self.image = animation[int(self.frame_index)]
		self.rect = self.image.get_rect(center = self.hitbox.center)

		if not self.vulnerable:
			alpha = self.wave_value()
			self.image.set_alpha(alpha)
		else:
			self.image.set_alpha(255)

	def cooldowns(self):
		current_time = pygame.time.get_ticks()
		if not self.can_attack:
			if current_time - self.attack_time >= self.attack_cooldown:
				self.can_attack = True

		if not self.vulnerable:
			if current_time - self.hit_time >= self.invincibility_duration:
				self.vulnerable = True

	def get_damage(self,player,attack_type):
		if self.vulnerable:
			self.hit_sound.play()
			self.direction = self.get_player_distance_direction(player)[1]
			if attack_type == 'weapon':
				self.health -= player.get_full_weapon_damage()
			else:
				self.health -= player.get_full_magic_damage()
			self.hit_time = pygame.time.get_ticks()
			self.vulnerable = False
	def check_death(self):
		if self.health <= 0:

			if self.monster_name == 'boss':
				# Processa eventos relacionados à morte do boss
				self.kill()
				self.trigger_death_particles(self.rect.center, self.monster_name)
				self.add_exp(self.exp)
				self.death_sound.play()

				# Define o tempo inicial para o cooldown da tela de vitória
				self.death_start_time = pygame.time.get_ticks()

				# Primeiro, espera 2 segundos antes de exibir a tela de vitória
				while pygame.time.get_ticks() - self.death_start_time < 800:  # 2 segundos em milissegundos
					# Durante esses 2 segundos, o jogo não mostra nada
					self.attack_cooldown = self.attack_cooldown

				# Após os 2 segundos, exibe a tela de Vitória
				pygame.font.init()
				font = pygame.font.Font(None, 100)
				small_font = pygame.font.Font(None, 40)

				# Texto principal
				text = font.render("VOCÊ VENCEU!", True, (255, 215, 0))  # Dourado
				text_rect = text.get_rect(center=(pygame.display.get_surface().get_width() // 2, 
												pygame.display.get_surface().get_height() // 2 - 100))

				# Texto secundário
				subtext = small_font.render("Pressione ESC para sair", True, (255, 255, 255))  # Branco
				subtext_rect = subtext.get_rect(center=(pygame.display.get_surface().get_width() // 2, 
														pygame.display.get_surface().get_height() // 2 + 100))

				pygame.mixer.stop()  # Silencia a música

				# Música de vitória
				victory_sound = pygame.mixer.Sound('som/musicavitoria.wav')  # Insira o caminho para o som de vitória
				victory_sound.play()

				# Loop da tela de Vitória
				particle_timer = pygame.time.get_ticks()  # Controle de partículas
				particles = []  # Lista para armazenar partículas
				running = True

				# Exibe a tela de vitória com partículas caindo
				while running:
					# Preenche a tela com um gradiente ou cor bonita
					screen = pygame.display.get_surface()
					screen.fill((25, 25, 112))  # Fundo azul escuro

					# Adorna com partículas (confetes caindo)
					if pygame.time.get_ticks() - particle_timer > 50:  # Cria partículas a cada 50ms
						for _ in range(10):  # Adiciona várias partículas de confetes
							particle = {
								"pos": [pygame.display.get_surface().get_width() // 2, 0],
								"vel": [random.randint(-3, 3), random.randint(1, 4)],
								"color": random.choice([(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]),  # Cores vibrantes
								"size": random.randint(3, 7)
							}
							particles.append(particle)
						particle_timer = pygame.time.get_ticks()

					# Atualiza e desenha partículas
					for particle in particles:
						particle["pos"][0] += particle["vel"][0]
						particle["pos"][1] += particle["vel"][1]
						pygame.draw.circle(screen, particle["color"], particle["pos"], particle["size"])

					# Remove partículas fora da tela
					particles = [p for p in particles if p["pos"][1] < pygame.display.get_surface().get_height()]

					# Exibe textos
					screen.blit(text, text_rect)
					screen.blit(subtext, subtext_rect)

					pygame.display.flip()

					# Eventos para sair do jogo
					for event in pygame.event.get():
						if event.type == pygame.QUIT:  # Fechar janela
							pygame.quit()
							sys.exit()
						if event.type == pygame.KEYDOWN:
							if event.key == pygame.K_ESCAPE:  # Sair ao apertar ESC
								pygame.quit()
								sys.exit()

				

			else:
				# Caso não seja o boss, processa a morte normalmente
				self.kill()
				self.trigger_death_particles(self.rect.center, self.monster_name)
				self.add_exp(self.exp)
				self.death_sound.play()


	def hit_reaction(self):
		if not self.vulnerable:
			self.direction *= -self.resistance

	def update(self):
		self.hit_reaction()
		self.move(self.speed)
		self.animate()
		self.cooldowns()
		self.check_death()

	def enemy_update(self,player):
		self.get_status(player)
		self.actions(player)
	
				