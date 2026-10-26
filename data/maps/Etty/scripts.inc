Etty_MapScripts::
	.byte 0

Etty_PlayersHouseSign::
    lockall
    msgbox Etty_PlayersHouseSign_Text, MSGBOX_DEFAULT
    releaseall
    end

Etty_PlayersHouseSign_Text:
    .string "{PLAYER}'s House$"
