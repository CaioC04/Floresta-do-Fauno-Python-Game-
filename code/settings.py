import pygame, sys
# predefinições
WIDTH    = 1280	
HEIGTH   = 720
FPS      = 60
TILESIZE = 64
HITBOX_OFFSET = {
	'player': -26,
	'object': -40,
	'grass': -10,
	'invisible': 0}

# UI 
BAR_HEIGHT = 20
HEALTH_BAR_WIDTH = 200
ENERGY_BAR_WIDTH = 140
ITEM_BOX_SIZE = 80
UI_FONT = 'graphics/font/joystix.ttf'
UI_FONT_SIZE = 18

# cores básicas
WATER_COLOR = '#71ddee'
UI_BG_COLOR = '#222222'
UI_BORDER_COLOR = '#111111'
TEXT_COLOR = '#EEEEEE'

# cores da HUD
HEALTH_COLOR = 'red'
ENERGY_COLOR = 'blue'
UI_BORDER_COLOR_ACTIVE = 'gold'

# menu upgrade
TEXT_COLOR_SELECTED = '#111111'
BAR_COLOR = '#EEEEEE'
BAR_COLOR_SELECTED = '#111111'
UPGRADE_BG_COLOR_SELECTED = '#EEEEEE'

# armas
weapon_data = {
	'sword': {'cooldown': 100, 'damage': 25,'graphic':'graphics/weapons/sword/full.png'},
}

# magica
magic_data = {
	'flame': {'strength': 5,'cost': 20,'graphic':'graphics/particles/flame/fire.png'},
	'heal' : {'strength': 20,'cost': 10,'graphic':'graphics/particles/heal/heal.png'}}

# monstros
monster_data = {
	'demon': {'health': 60,'exp':100,'damage':8,'attack_type': 'slash', 'attack_sound':'som/attack/slash.wav', 'speed': 2, 'resistance': 3, 'attack_radius': 80, 'notice_radius': 360},
	'boss': {'health': 620,'exp':250,'damage':15,'attack_type': 'claw',  'attack_sound':'som/attack/claw.wav','speed': 4, 'resistance': 3, 'attack_radius': 120, 'notice_radius': 600},
	'demon2': {'health': 120,'exp':110,'damage':16,'attack_type': 'thunder', 'attack_sound':'som/attack/fireball.wav', 'speed': 2, 'resistance': 3, 'attack_radius': 60, 'notice_radius': 350},}

