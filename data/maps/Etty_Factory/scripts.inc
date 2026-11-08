Etty_Factory_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Etty_Factory_OnTransition
	.byte 0

Etty_Factory_OnTransition:
	setrespawn HEAL_LOCATION_ETTY_FACTORY
	end

@ The Etty Factory heals ROBOMON; Eree's Lab is a different map.
Etty_Factory_Scientist::
	lock
	faceplayer
	msgbox Etty_Factory_HealQuestion, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Etty_Factory_HealDeclined
	special HealPlayerParty
	msgbox Etty_Factory_HealComplete, MSGBOX_DEFAULT
	release
	end

Etty_Factory_HealDeclined::
	msgbox Etty_Factory_HealDeclinedText, MSGBOX_DEFAULT
	release
	end

@ A unique, non-discardable key item. A full bag does not mark it obtained.
Etty_Factory_MysteriousMan::
	lock
	faceplayer
	@ The Bag is authoritative: a saved gift flag without the key item
	@ must not permanently strand the player without their WORLD MAP.
	@ Also reconcile older saves that own the item without the flag.
	@ Key items cannot normally be discarded; this repairs inconsistent saves.
	checkitem ITEM_WORLD_MAP
	goto_if_eq VAR_RESULT, TRUE, Etty_Factory_MysteriousManAlreadyHasMap
	msgbox Etty_Factory_MysteriousManGreeting, MSGBOX_DEFAULT
	additem ITEM_WORLD_MAP, 1
	goto_if_eq VAR_RESULT, FALSE, Etty_Factory_MysteriousManBagFull
	setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED
	@ ROBOMON uses sound effects only; never play the item fanfare music.
	playse SE_SUCCESS
	msgbox Etty_Factory_MysteriousManGivesMap, MSGBOX_DEFAULT
	release
	end

@ Reconcile older saves: owning the key item means the gift is complete.
Etty_Factory_MysteriousManAlreadyHasMap::
	setflag FLAG_ROBOMON_WORLD_MAP_RECEIVED
	goto Etty_Factory_MysteriousManRepeat

Etty_Factory_MysteriousManBagFull::
	msgbox Etty_Factory_MysteriousManBagFullText, MSGBOX_DEFAULT
	release
	end

Etty_Factory_MysteriousManRepeat::
	msgbox Etty_Factory_MysteriousManRepeatText, MSGBOX_DEFAULT
	release
	end

@ Bookshelves in the Factory are Billy The Robot comics, not generic books.
Etty_Factory_ComicsShelf::
	msgbox Etty_Factory_ComicsShelfText, MSGBOX_SIGN
	closemessage
	end

Etty_Factory_ComicsShelfText:
	.string "The shelves are full of\n"
	.string "Billy The Robot comics…\p"
	.string "Billy The Robot 3:\n"
	.string "A Cat’s Claw,\p"
	.string "Billy The Robot 6:\n"
	.string "Welcome The Baddies\n"
	.string "and more!$"

Etty_Factory_Machinery::
	msgbox Etty_Factory_MachineryText, MSGBOX_SIGN
	closemessage
	end

Etty_Factory_HealQuestion:
	.string "Welcome to the Factory!\p"
	.string "Shall I heal your ROBOMON?$"

Etty_Factory_HealComplete:
	.string "Your ROBOMON are all healed!$"

Etty_Factory_HealDeclinedText:
	.string "Come back whenever you need\n"
	.string "a heal!$"

Etty_Factory_MysteriousManGreeting:
	.string "Hey, kid, I got somethin'\n"
	.string "for ya.$"

Etty_Factory_MysteriousManGivesMap:
	.string "Mysterious Man gave you\n"
	.string "a WORLD MAP!$"

Etty_Factory_MysteriousManBagFullText:
	.string "Your Bag is full! Come back\n"
	.string "when you've made room.$"

Etty_Factory_MysteriousManRepeatText:
	.string "Keep that WORLD MAP handy,\n"
	.string "kid!$"

Etty_Factory_MachineryText:
	.string "A humming machine is running.$"
