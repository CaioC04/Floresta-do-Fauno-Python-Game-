import pygame 
from settings import *
from support import import_folder
from entity import Entity

class Player(Entity):
	def __init__(self,pos,groups,obstacle_sprites,create_attack,destroy_attack,create_magic):
		super().__init__(groups)
		self.image = pygame.image.load('graphics/test/player.png').convert_alpha()
		self.rect = self.image.get_rect(topleft = pos)
		self.hitbox = self.rect.inflate(-6,HITBOX_OFFSET['player'])

		# graphics setup
		self.import_player_assets()
		self.status = 'down'

		# movement 
		self.attacking = False
		self.attack_cooldown = 400
		self.attack_time = None
		self.obstacle_sprites = obstacle_sprites
		self.speedup = False
		self.speedcooldown = 50
		self.contadortempospeed = 0
		self.canspeedup = True
		self.lastq = 500
		self.cooldownq = 150

		# weapon
		self.create_attack = create_attack
		self.destroy_attack = destroy_attack
		self.weapon_index = 0
		self.weapon = list(weapon_data.keys())[self.weapon_index]
		self.can_switch_weapon = True
		self.weapon_switch_time = None
		self.switch_duration_cooldown = 200

		# magic 
		self.create_magic = create_magic
		self.magic_index = 0
		self.magic = list(magic_data.keys())[self.magic_index]
		self.can_switch_magic = True
		self.magic_switch_time = None

		# stats
		self.stats = {'health': 50,'energy':60,'attack': 10,'magic': 4,'speed': 5}
		self.max_stats = {'health': 150, 'energy': 140, 'attack': 20, 'magic' : 10, 'speed': 10}
		self.upgrade_cost = {'health': 100, 'energy': 100, 'attack': 100, 'magic' : 100, 'speed': 100}
		self.health = self.stats['health'] * 0.5
		self.energy = self.stats['energy'] * 0.8
		self.exp = 5000
		self.speed = self.stats['speed']
		

		# damage timer
		self.vulnerable = True
		self.hurt_time = None
		self.invulnerability_duration = 500

		# import a sound
		self.dash_sound = pygame.mixer.Sound('som/dash.wav')
		self.weapon_attack_sound = pygame.mixer.Sound('som/sword.wav')
		self.weapon_attack_sound.set_volume(0.4)
		self.death_sound = pygame.mixer.Sound('som/death.wav')
	def import_player_assets(self):
		character_path = 'graphics/player/'
		self.animations = {'up': [],'down': [],'left': [],'right': [],
			'right_idle':[],'left_idle':[],'up_idle':[],'down_idle':[],
			'right_attack':[],'left_attack':[],'up_attack':[],'down_attack':[]}

		for animation in self.animations.keys():
			full_path = character_path + animation
			self.animations[animation] = import_folder(full_path)

	def input(self):
		if not self.attacking:
			keys = pygame.key.get_pressed()

			# movement input
			if keys[pygame.K_UP]:
				self.direction.y = -1
				self.status = 'up'
			elif keys[pygame.K_DOWN]:
				self.direction.y = 1
				self.status = 'down'
			else:
				self.direction.y = 0

			if keys[pygame.K_RIGHT]:
				self.direction.x = 1
				self.status = 'right'
			elif keys[pygame.K_LEFT]:
				self.direction.x = -1
				self.status = 'left'
			else:
				self.direction.x = 0
			

			# attack input 
			if keys[pygame.K_SPACE]:
				self.attacking = True
				self.attack_time = pygame.time.get_ticks()
				self.create_attack()
				self.weapon_attack_sound.play()

			# magic input 
			if keys[pygame.K_LCTRL]:
				self.attacking = True
				self.attack_time = pygame.time.get_ticks()
				style = list(magic_data.keys())[self.magic_index]
				strength = list(magic_data.values())[self.magic_index]['strength'] + self.stats['magic']
				cost = list(magic_data.values())[self.magic_index]['cost']
				self.create_magic(style,strength,cost)

			if keys[pygame.K_q] and self.lastq >= self.cooldownq:
				self.dash_sound.play()
				self.speedup = True
				self.lastq = 0
				self.contadortempospeed = pygame.time.get_ticks()
				

			if keys[pygame.K_e] and self.can_switch_magic:
				self.can_switch_magic = False
				self.magic_switch_time = pygame.time.get_ticks()
				
				if self.magic_index < len(list(magic_data.keys())) - 1:
					self.magic_index += 1
				else:
					self.magic_index = 0

				self.magic = list(magic_data.keys())[self.magic_index]

	
	
	def get_status(self):

		# idle status
		if self.direction.x == 0 and self.direction.y == 0:
			if not 'idle' in self.status and not 'attack' in self.status:
				self.status = self.status + '_idle'
		if self.speedup:
			self.speed = 70
		else: self.speed = self.stats['speed'] 
		if self.attacking:
			self.direction.x = 0
			self.direction.y = 0
			if not 'attack' in self.status:
				if 'idle' in self.status:
					self.status = self.status.replace('_idle','_attack')
				else:
					self.status = self.status + '_attack'
		else:
			if 'attack' in self.status:
				self.status = self.status.replace('_attack','')

	def cooldowns(self):
		current_time = pygame.time.get_ticks()
				

		if self.attacking:
			if current_time - self.attack_time >= self.attack_cooldown + weapon_data[self.weapon]['cooldown']:
				self.attacking = False
				self.destroy_attack()

		if not self.can_switch_weapon:
			if current_time - self.weapon_switch_time >= self.switch_duration_cooldown:
				self.can_switch_weapon = True

		if not self.can_switch_magic:
			if current_time - self.magic_switch_time >= self.switch_duration_cooldown:
				self.can_switch_magic = True

		if not self.vulnerable:
			if current_time - self.hurt_time >= self.invulnerability_duration:
				self.vulnerable = True
		if self.speedup:
			if current_time - self.contadortempospeed >= self.speedcooldown:
				self.speedup = False
			


	def animate(self):
		animation = self.animations[self.status]

		# loop over the frame index 
		self.frame_index += self.animation_speed
		if self.frame_index >= len(animation):
			self.frame_index = 0

		# set the image
		self.image = animation[int(self.frame_index)]
		self.rect = self.image.get_rect(center = self.hitbox.center)

		# flicker 
		if not self.vulnerable:
			alpha = self.wave_value()
			self.image.set_alpha(alpha)
		else:
			self.image.set_alpha(255)

	def get_full_weapon_damage(self):
		base_damage = self.stats['attack']
		weapon_damage = weapon_data[self.weapon]['damage']
		return base_damage + weapon_damage

	def get_full_magic_damage(self):
		base_damage = self.stats['magic']
		spell_damage = magic_data[self.magic]['strength']
		return base_damage + spell_damage

	def get_value_by_index(self,index):
		return list(self.stats.values())[index]

	def get_cost_by_index(self,index):
		return list(self.upgrade_cost.values())[index]

	def energy_recovery(self):
		if self.energy < self.stats['energy']:
			self.energy += 0.01 * self.stats['magic']
		else:
			self.energy = self.stats['energy']

	def health_recovery(self):
		if self.health < self.stats['health']:
			self.health += 0.0005 * self.stats['health']
		else:
			self.health = self.stats['health']
	
	def check_death_player(self):
		if self.health <= 0:
			# Toca o som de morte
			self.death_sound.play()
			
			# Remove o jogador da tela
			self.kill()


		# Inicializa a fonte para exibir "GAME OVER"
			pygame.font.init()
			font = pygame.font.Font(None, 74)
			small_font = pygame.font.Font(None, 36)

			# Texto principal
			text = font.render("GAME OVER", True, (255, 0, 0))  # Vermelho
			text_rect = text.get_rect(center=(pygame.display.get_surface().get_width() // 2, 
											pygame.display.get_surface().get_height() // 2 - 50))

			# Texto secundário
			subtext = small_font.render("Pressione ESC para sair", True, (255, 255, 255))  # Branco
			subtext_rect = subtext.get_rect(center=(pygame.display.get_surface().get_width() // 2, 
													pygame.display.get_surface().get_height() // 2 + 50))
			pygame.mixer.stop()  # Silencia a música
			# Loop da tela de Game Over
			while True:
				# Preenche a tela com preto
				pygame.display.get_surface().fill((0, 0, 0))  # Fundo preto
				pygame.display.get_surface().blit(text, text_rect)
				pygame.display.get_surface().blit(subtext, subtext_rect)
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

			
					

			
			
	def atualizar_lastq(self):
		self.lastq += 1  # Acrescenta 1 ao contador de ticks a cada ciclo
		
				
				

	def update(self):
		self.input()
		self.cooldowns()
		self.get_status()
		self.animate()
		self.move(self.speed)
		self.energy_recovery()
		self.health_recovery()
		self.check_death_player()
		self.atualizar_lastq()