Etty_RoboMart_MapScripts::
	.byte 0

Etty_RoboMart_Clerk::
	lock
	faceplayer
	msgbox Etty_RoboMart_Welcome, MSGBOX_DEFAULT
	pokemart Etty_RoboMart_Stock
	msgbox Etty_RoboMart_Thanks, MSGBOX_DEFAULT
	release
	end

	.align 2
Etty_RoboMart_Stock:
	.2byte ITEM_POKE_BALL
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_ESCAPE_ROPE
	pokemartlistend

@ Interacting with RoboMart's display shelves, not the clerk's stock menu.
Etty_RoboMart_PartsDisplay::
	msgbox Etty_RoboMart_PartsDisplayText, MSGBOX_SIGN
	end

Etty_RoboMart_PartsDisplayText:
	.string "There's so many robot fixing\n"
	.string "parts here!$"

Etty_RoboMart_Welcome:
	.string "Welcome to the RoboMart!\n"
	.string "Need Roboboards or supplies?$"

Etty_RoboMart_Thanks:
	.string "Come back soon!$"
