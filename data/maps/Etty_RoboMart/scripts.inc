Etty_RoboMart_MapScripts::
	.byte 0

Etty_RoboMart_Clerk::
	lock
	faceplayer
	msgbox Etty_RoboMart_Welcome, MSGBOX_DEFAULT
	goto_if_set FLAG_CHIBI_DISC_GIVEN, Etty_RoboMart_DiscShop
	pokemart Etty_RoboMart_Stock
	goto Etty_RoboMart_EndShop
Etty_RoboMart_DiscShop::
	pokemart Etty_RoboMart_DiscStock
Etty_RoboMart_EndShop:
	msgbox Etty_RoboMart_Thanks, MSGBOX_DEFAULT
	release
	end

	.align 2
Etty_RoboMart_DiscStock:
    .2byte ITEM_ULTRA_BALL
    .2byte ITEM_POKE_BALL
    .2byte ITEM_POTION
    .2byte ITEM_ANTIDOTE
	.2byte ITEM_SUN_STONE
	.2byte ITEM_MOON_STONE
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_REVIVE
    pokemartlistend
Etty_RoboMart_Stock:
	.2byte ITEM_POKE_BALL
	.2byte ITEM_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_SUN_STONE
	.2byte ITEM_MOON_STONE
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_REVIVE
	pokemartlistend

@ Interacting with RoboMart's display shelves, not the clerk's stock menu.
Etty_RoboMart_PartsDisplay::
	msgbox Etty_RoboMart_PartsDisplayText, MSGBOX_SIGN
	closemessage
	end

Etty_RoboMart_PartsDisplayText:
	.string "There's so many robot fixing\n"
	.string "parts here!$"

Etty_RoboMart_Welcome:
	.string "Welcome to the RoboMart!\n"
	.string "Need Roboboards or supplies?$"

Etty_RoboMart_Thanks:
	.string "Come back soon!$"

Etty_RoboMart_GearQuiz::
    lock
    faceplayer
    goto_if_set FLAG_ETTY_GEAR_QUIZ_REWARDED, Etty_RoboMart_GearQuizRepeat
    msgbox Etty_RoboMart_GearQuizQuestion, MSGBOX_DEFAULT
    multichoice 0, 6, MULTI_ETTY_GEAR_QUIZ, FALSE
    goto_if_eq VAR_RESULT, MULTI_B_PRESSED, Etty_RoboMart_GearQuizDone
    goto_if_ne VAR_RESULT, 0, Etty_RoboMart_GearQuizWrong
    additem ITEM_RARE_CANDY, 5
    goto_if_eq VAR_RESULT, FALSE, Etty_RoboMart_GearQuizFull
    setflag FLAG_ETTY_GEAR_QUIZ_REWARDED
    msgbox Etty_RoboMart_GearQuizCorrect, MSGBOX_DEFAULT
    playse SE_SUCCESS
    msgbox Etty_RoboMart_GearQuizReceived, MSGBOX_DEFAULT
    goto Etty_RoboMart_GearQuizDone

Etty_RoboMart_GearQuizWrong:
    msgbox Etty_RoboMart_GearQuizTryAgain, MSGBOX_DEFAULT
    goto Etty_RoboMart_GearQuizDone

Etty_RoboMart_GearQuizFull:
    msgbox Etty_RoboMart_GearQuizNoRoom, MSGBOX_DEFAULT
    goto Etty_RoboMart_GearQuizDone

Etty_RoboMart_GearQuizRepeat:
    msgbox Etty_RoboMart_GearQuizThanks, MSGBOX_DEFAULT
Etty_RoboMart_GearQuizDone:
    release
    end

Etty_RoboMart_GearQuizQuestion:
    .string "I wonder what these Gears do..$"

Etty_RoboMart_GearQuizCorrect:
    .string "What? Oh! They do!\n"
    .string "Thank you so much!\p"
    .string "Here take a few!$"

Etty_RoboMart_GearQuizReceived:
    .string "You received five Gears!$"

Etty_RoboMart_GearQuizTryAgain:
    .string "Hmm… I don’t think that’s right.$"

Etty_RoboMart_GearQuizNoRoom:
    .string "Your Bag is full! Make some room\n"
    .string "and I’ll give you the Gears.$"

Etty_RoboMart_GearQuizThanks:
    .string "Thanks for telling me about Gears!$"
