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
	.2byte ITEM_ANTIDOTE
	pokemartlistend

Etty_RoboMart_Welcome:
	.string "Welcome to the RoboMart!\\n"
	.string "Need Roboboards or supplies?$"

Etty_RoboMart_Thanks:
	.string "Come back soon!$"
