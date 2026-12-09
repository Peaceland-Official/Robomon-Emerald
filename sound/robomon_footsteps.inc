	.include "sound/MPlayDef.s"

	@ Authentic GBA percussion, with a short transient and a softer body.
	@ Low-priority steps do not cut off menu, object and battle effects.
	.align 2
robomon_step_voices:
	voice_noise_alt Cn3, 0, 0, 0, 2, 0, 1  @ soft gravel / grass
	voice_noise_alt Cn3, 0, 1, 0, 1, 0, 1  @ sharper metal attack
	voice_square_2_alt Cn3, 0, 0, 0, 2, 0, 1  @ brief metal resonance
	voice_square_2_alt Cn3, 0, 1, 0, 1, 0, 1  @ muted wooden tap

	.macro robomon_step name:req, voice:req, note:req, volume:req
	.align 2
\name:
	.byte 1, 0, 1, 0
	.4byte robomon_step_voices
	.4byte \name\()_track
\name\()_track:
	.byte KEYSH, 0, TEMPO, 75, VOICE, \voice, VOL, \volume
	.byte N04, \note, v120, W06, FINE
	.endm

	.macro robomon_metal_step name:req, hit:req, ring:req, volume:req
	.align 2
\name:
	.byte 2, 0, 1, 0
	.4byte robomon_step_voices
	.4byte \name\()_hit, \name\()_ring
\name\()_hit:
	.byte KEYSH, 0, TEMPO, 75, VOICE, 1, VOL, 36
	.byte N02, \hit, v112, W04, FINE
\name\()_ring:
	.byte KEYSH, 0, VOICE, 2, VOL, \volume
	.byte N05, \ring, v108, W07, FINE
	.endm

	robomon_step se_robomon_step_ground_a, 0, Cn3, 48
	robomon_step se_robomon_step_ground_b, 0, As2, 43
	robomon_metal_step se_robomon_step_metal_a, Dn3, En4, 33
	robomon_metal_step se_robomon_step_metal_b, Cs3, Ds4, 30
	robomon_step se_robomon_step_wood_a, 3, As1, 44
	robomon_step se_robomon_step_wood_b, 3, Gn1, 39
