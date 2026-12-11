.set noreorder
.text
.globl hd_bind
.ent hd_bind
hd_bind:
    move $t0, $a2
    move $t1, $a3
    lw $t2, 16($sp)
    addiu $a2, $zero, 5
    lui $t9, 0x08c0
    ori $t9, $t9, 0xf5b4
    jr $t9
    move $a3, $zero
.end hd_bind

.globl hd_name_join
.ent hd_name_join
hd_name_join:
    addiu $sp, $sp, -32
    sw $a0, 16($sp)
    sw $a1, 20($sp)
    sw $ra, 24($sp)
    jal hd_person_name
    nop
    lw $ra, 24($sp)
    lw $a0, 16($sp)
    lw $a1, 20($sp)
    beqz $v0, stock_join
    addiu $sp, $sp, 32
    # The stock caller immediately returns s1 as its joined-name pointer.
    jr $ra
    move $s1, $v0
stock_join:
    lui $t9, 0x08bf
    ori $t9, $t9, 0xe178
    jr $t9
    nop
.end hd_name_join

.globl hd_roster_name
.ent hd_roster_name
hd_roster_name:
    # The stock renderer keeps the list object in s0 until the width callback
    # returns. Fit stallion names and sires in their respective columns.
    lw $t0, 0x38($s0)
    lw $t0, 0x64($t0)
    move $t3, $zero
    lui $t1, 0x088f
    ori $t2, $t1, 0xf568
    beq $t0, $t2, auction_roster_fit
    addiu $t1, $zero, 3
    lui $t1, 0x088f
    ori $t2, $t1, 0xc4f8
    bne $t0, $t2, personnel_roster
    addiu $t1, $zero, 208
    beq $v0, $t1, horse_roster_fit
    addiu $t1, $zero, 112
    beq $v0, $t1, horse_roster_fit
    nop
    b roster_continue
    nop
auction_roster_fit:
    # The first view's Sire column extends behind the scrolling viewport edge.
    bne $s3, $t1, horse_roster_fit
    addiu $t2, $zero, 224
    beql $v0, $t2, horse_roster_fit
    addiu $t3, $zero, 112
horse_roster_fit:
    # Start from the standard Roman proportions instead of the small kana preset.
    ori $fp, $zero, 16
    b roster_fit
    ori $s1, $zero, 10
personnel_roster:
    bnez $s3, roster_continue
    nop
    lui $t1, 0x0890
    ori $t2, $t1, 0xa658
    beq $t0, $t2, roster_fit
    ori $t2, $t1, 0xb19c
    bne $t0, $t2, roster_continue
    nop
roster_fit:
    move $s0, $v0
    addiu $sp, $sp, -32
    sw $ra, 28($sp)
    move $a0, $s2
    move $a1, $fp
    move $a2, $s1
    bnez $t3, 1f
    move $a3, $s0
    move $t3, $s0
1:
    jal hd_roster_name_size
    move $a3, $t3
    lw $ra, 28($sp)
    addiu $sp, $sp, 32
    andi $s1, $v0, 0xff
    srl $fp, $v0, 8
    andi $fp, $fp, 0xff
    srl $a3, $v0, 16
    sb $fp, 0x20($s5)
    sb $s1, 0x21($s5)
    sb $a3, 0x22($s5)
    move $v0, $s0
roster_continue:
    move $s0, $v0
    lui $t0, 0x0882
    ori $t0, $t0, 0xbc48
    jr $t0
    move $a0, $s2
.end hd_roster_name

.globl hd_stallion_text
.ent hd_stallion_text
hd_stallion_text:
    b fit_panel_text
    move $t7, $zero
.end hd_stallion_text

.globl hd_dictionary_initial
.ent hd_dictionary_initial
hd_dictionary_initial:
    sll $t0, $a0, 2
    lui $t1, %hi(hd_dictionary_inverse)
    addiu $t1, $t1, %lo(hd_dictionary_inverse)
    addu $t0, $t0, $t1
    lw $v0, ($t0)
    andi $s1, $v0, 0xffff
    jr $ra
    srl $v0, $v0, 16
.end hd_dictionary_initial

.globl hd_dictionary_jump
.ent hd_dictionary_jump
hd_dictionary_jump:
    sll $t0, $a0, 2
    lui $t1, %hi(hd_dictionary_inverse)
    addiu $t1, $t1, %lo(hd_dictionary_inverse)
    addu $t0, $t0, $t1
    lw $v0, ($t0)
    andi $s2, $v0, 0xffff
    jr $ra
    srl $v0, $v0, 16
.end hd_dictionary_jump

.globl hd_dictionary_wrap_entry
.ent hd_dictionary_wrap_entry
hd_dictionary_wrap_entry:
    j hd_dictionary_wrap
    move $a2, $s3
.end hd_dictionary_wrap_entry

.globl hd_pedigree_text
.ent hd_pedigree_text
hd_pedigree_text:
    addiu $t7, $zero, 1
fit_panel_text:
    # The text renderer takes its fifth and sixth arguments in t0 and t1.
    addiu $sp, $sp, -64
    sw $ra, 60($sp)
    sw $a0, 40($sp)
    sw $a1, 36($sp)
    sw $a2, 32($sp)
    sw $a3, 28($sp)
    sw $t0, 24($sp)
    sw $t1, 20($sp)
    lw $t2, 8($a0)
    lw $t3, 12($a0)
    lw $t4, 16($a0)
    sw $t2, 44($sp)
    sw $t3, 48($sp)
    sw $t4, 52($sp)
    move $a1, $t1
    move $a2, $a3
    jal hd_fit_stallion_font
    move $a3, $t7
    lw $a0, 40($sp)
    lw $a1, 36($sp)
    lw $a2, 32($sp)
    lw $a3, 28($sp)
    lw $t0, 24($sp)
    lw $t1, 20($sp)
    lui $t9, 0x0882
    ori $t9, $t9, 0x0f70
    jalr $t9
    nop
    lw $t0, 40($sp)
    lw $t1, 44($sp)
    lw $t2, 48($sp)
    lw $t3, 52($sp)
    sw $t1, 8($t0)
    sw $t2, 12($t0)
    sw $t3, 16($t0)
    lw $ra, 60($sp)
    jr $ra
    addiu $sp, $sp, 64
.end hd_pedigree_text

.globl hd_racehorse_age_text
.ent hd_racehorse_age_text
hd_racehorse_age_text:
    # The formatting call carries the sex string and age in t0 and t1.
    addiu $sp, $sp, -32
    sw $ra, 28($sp)
    sw $a0, 24($sp)
    sw $a1, 20($sp)
    sw $a2, 16($sp)
    move $a0, $t0
    jal hd_racehorse_age
    move $a1, $t1
    lw $ra, 28($sp)
    lw $a0, 24($sp)
    lw $a1, 20($sp)
    lw $a2, 16($sp)
    addiu $sp, $sp, 32
    ori $a3, $zero, 0x2a
    move $t0, $zero
    j hd_stallion_text
    move $t1, $v0
.end hd_racehorse_age_text

.globl hd_ime_latin
.ent hd_ime_latin
hd_ime_latin:
    # This exit is shared by the input forms with all four script choices.
    # The stock delay slot has already installed the available-choice mask.
    addiu $v0, $zero, 1
    jr $ra
    sw $v0, 0x1b8($a0)
.end hd_ime_latin

.globl hd_owner_surname
.ent hd_owner_surname
hd_owner_surname:
    j hd_owner_edit
    move $a3, $zero
.end hd_owner_surname

.globl hd_owner_given
.ent hd_owner_given
hd_owner_given:
    j hd_owner_edit
    addiu $a3, $zero, 1
.end hd_owner_given

.globl hd_owner_nickname
.ent hd_owner_nickname
hd_owner_nickname:
    j hd_owner_edit
    addiu $a3, $zero, 10
.end hd_owner_nickname

.globl hd_owner_address_menu
.ent hd_owner_address_menu
hd_owner_address_menu:
    # The menu's stock renderer uses aligned 16-byte stack buffers.
    addiu $sp, $sp, -32
    sw $ra, 28($sp)
    lui $t9, 0x0882
    ori $t9, $t9, 0x07c8
    lui $a3, %hi(hd_owner_address_label)
    addiu $a3, $a3, %lo(hd_owner_address_label)
    jalr $t9
    addiu $a0, $zero, 3
    lw $ra, 28($sp)
    addiu $t0, $zero, 2
    bnel $v0, $t0, 1f
    nop
    addiu $v0, $zero, 6
1:
    jr $ra
    addiu $sp, $sp, 32
.end hd_owner_address_menu

.globl hd_owner_address_label
.ent hd_owner_address_label
hd_owner_address_label:
    addiu $t0, $zero, 2
    beq $a0, $t0, 1f
    nop
    lui $t9, 0x0881
    ori $t9, $t9, 0x3c08
    jr $t9
    nop
1:
    lui $v0, %hi(owner_nickname_label)
    jr $ra
    addiu $v0, $v0, %lo(owner_nickname_label)
.end hd_owner_address_label

.pushsection .rodata
owner_nickname_label:
    .asciz "Nickname"
.popsection

.globl hd_owner_keyboard
.ent hd_owner_keyboard
hd_owner_keyboard:
    move $t0, $a2
    move $t1, $a3
    move $a3, $a1
    move $a1, $a0
    lw $a2, 16($sp)
    # The native keyboard's rendering calls require a 16-byte aligned stack.
    move $t2, $sp
    srl $sp, $sp, 4
    sll $sp, $sp, 4
    addiu $sp, $sp, -32
    sw $t2, 24($sp)
    sw $ra, 28($sp)
    lui $t9, 0x0881
    ori $t9, $t9, 0x9d30
    jalr $t9
    move $a0, $t1
    lw $ra, 28($sp)
    jr $ra
    lw $sp, 24($sp)
.end hd_owner_keyboard

.globl hd_fixed_bank_cursor
.ent hd_fixed_bank_cursor
hd_fixed_bank_cursor:
    lui $t0, 0x0883
    ori $t0, $t0, 0x3a14
    jr $t0
    sh $zero, 0xa0e($s1)
.end hd_fixed_bank_cursor

.globl hd_allocate_dialogue_slots
.ent hd_allocate_dialogue_slots
hd_allocate_dialogue_slots:
    move $a2, $a0
    move $a0, $zero
    move $a1, $zero
    addiu $a3, $zero, -1
    addiu $t0, $zero, 0x20
    lui $t9, 0x08c3
    ori $t9, $t9, 0x16a8
    jr $t9
    move $t1, $zero
.end hd_allocate_dialogue_slots

.globl hd_new_dialogue_glyph
.ent hd_new_dialogue_glyph
hd_new_dialogue_glyph:
    move $a1, $zero
    move $a2, $zero
    addiu $a3, $zero, 0x40
    addiu $t0, $zero, 1
    lui $t9, 0x0882
    ori $t9, $t9, 0xda74
    jr $t9
    addiu $t1, $zero, 9
.end hd_new_dialogue_glyph

.globl hd_dialogue_fit
.ent hd_dialogue_fit
hd_dialogue_fit:
    j hd_dialogue_before_glyph
    move $a3, $s1
.end hd_dialogue_fit

.globl hd_dialogue_pen
.ent hd_dialogue_pen
hd_dialogue_pen:
    move $a3, $a2
    move $a2, $a1
    move $a1, $s3
    j hd_dialogue_update_pen
    move $a0, $s1
.end hd_dialogue_pen

.globl hd_dialogue_text
.ent hd_dialogue_text
hd_dialogue_text:
    # Let the stock text object create and color the child before changing X.
    addiu $sp, $sp, -48
    sw $a0, 32($sp)
    sw $ra, 36($sp)
    lui $t9, 0x08c2
    ori $t9, $t9, 0x9564
    jalr $t9
    nop
    lw $a0, 32($sp)
    lw $ra, 36($sp)
    move $a1, $s1
    move $a2, $s2
    j hd_place_dialogue_glyph
    addiu $sp, $sp, 48
.end hd_dialogue_text

.globl hd_dialogue_uv
.ent hd_dialogue_uv
hd_dialogue_uv:
    # The binding method copies the leaf texture pointer from 0x4c to 0x34.
    lw $t1, 0x34($a0)
    lui $t2, %hi(hd_dialogue_tiles)
    addiu $t2, $t2, %lo(hd_dialogue_tiles)
    sltu $t3, $t1, $t2
    bnez $t3, dialogue_standard_uv
    lui $t2, %hi(hd_dialogue_tiles_end)
    addiu $t2, $t2, %lo(hd_dialogue_tiles_end)
    sltu $t3, $t1, $t2
    beqz $t3, dialogue_standard_uv
    addiu $t1, $zero, 32
    sb $t1, 0x2d($a0)
    addiu $t2, $zero, 5
    sb $t2, 0x2e($a0)
    sb $t2, 0x2f($a0)
    move $a1, $zero
    move $a3, $t1
    lui $t9, 0x08c2
    ori $t9, $t9, 0x5410
    jr $t9
    move $t0, $t1
dialogue_standard_uv:
    j hd_standard_uv
    nop
.end hd_dialogue_uv

.globl hd_dialogue_circle_raw
.ent hd_dialogue_circle_raw
hd_dialogue_circle_raw:
    # Circle reveals a page only during the per-glyph wait. Scripted waits
    # and the completed-page prompt still handle Circle in the stock code.
    andi $t0, $v0, 0x2000
    beqz $t0, circle_yield
    lw $t1, 0x14($sp)
    lui $t2, 0x0883
    ori $t2, $t2, 0x20c4
    bne $t1, $t2, circle_wait_done
    nop
    lw $t1, 0x334($s0)
    lw $t2, 0x20($t1)
    andi $t0, $t2, 0x2000
    bnez $t0, circle_yield
    ori $t2, $t2, 0x2000
    sw $t2, 0x20($t1)
circle_reveal:
    addiu $s4, $zero, 1
circle_wait_done:
    lui $t9, 0x0883
    ori $t9, $t9, 0x0388
    jr $t9
    nop
circle_yield:
    lui $t9, 0x0883
    ori $t9, $t9, 0x0358
    jr $t9
    move $a0, $s0
.end hd_dialogue_circle_raw

.globl hd_dialogue_circle_polled
.ent hd_dialogue_circle_polled
hd_dialogue_circle_polled:
    beqz $a0, circle_check_timer
    lw $t1, 0x14($sp)
    lui $t2, 0x0883
    ori $t2, $t2, 0x20c4
    bne $t1, $t2, circle_wait_done
    lw $t1, 0x334($s0)
    lw $t2, 0x24($t1)
    andi $t0, $t2, 0x2000
    beqz $t0, circle_reveal
    nop
circle_check_timer:
    lui $t9, 0x0883
    ori $t9, $t9, 0x0378
    jr $t9
    nop
.end hd_dialogue_circle_polled

.globl hd_dialogue_after_space
.ent hd_dialogue_after_space
hd_dialogue_after_space:
    bnez $v0, dialogue_wrap
    addiu $t0, $zero, 32
    bne $s2, $t0, dialogue_no_wrap
    addiu $a2, $sp, 0x1c
    addiu $sp, $sp, -24
    sw $ra, 20($sp)
    move $a0, $s1
    jal hd_dialogue_break
    move $a1, $s6
    lw $ra, 20($sp)
    bnez $v0, dialogue_wrap
    addiu $sp, $sp, 24
dialogue_no_wrap:
    lui $t0, 0x0883
    ori $t0, $t0, 0x2210
    jr $t0
    move $a0, $s2
dialogue_wrap:
    lui $t0, 0x0883
    ori $t0, $t0, 0x20f0
    jr $t0
    move $a0, $s2
.end hd_dialogue_after_space
