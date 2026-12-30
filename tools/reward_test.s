.set noreorder
.set noat
.set nomacro
.option pic0

.section .fairduel,"ax",@progbits
.balign 4

.globl fair_deliver
.globl fair_draw

# ==========================================
# ENTREGA DAS CINCO RECOMPENSAS
# Endereco: 0x80012A98
# ==========================================

fair_deliver:
    addiu $sp,$sp,-24
    sw    $ra,20($sp)
    sw    $s0,16($sp)

    lui   $s0,0x8010
    addiu $s0,$s0,-6346

deliver_loop:
    lhu   $a0,0($s0)
    sh    $zero,0($s0)

    addiu $t0,$a0,-1
    sltiu $t0,$t0,722

    beq   $t0,$zero,deliver_next
    addiu $s0,$s0,2

    jal   original_deliver
    nop

deliver_next:
    andi  $t0,$s0,0x000F
    bne   $t0,$zero,deliver_loop
    nop

    lw    $ra,20($sp)
    lw    $s0,16($sp)
    jr    $ra
    addiu $sp,$sp,24

# Preservar entrada da rotina de finalizacao

.org 0x50

    jr    $ra
    nop

# ==========================================
# SORTEIO ANTECIPADO
# Endereco: 0x80012AF0
# ==========================================

.org 0x58

fair_draw:
    addiu $sp,$sp,-32
    sw    $ra,28($sp)
    sw    $s0,24($sp)
    sw    $s1,20($sp)

    addu  $s0,$a0,$zero

    lui   $s1,0x8010
    addiu $s1,$s1,-6346

draw_loop:
    jal   original_draw
    addu  $a0,$s0,$zero

    bne   $v0,$zero,draw_store
    addu  $a0,$s0,$zero

    # Segunda tentativa se o ID for zero
    jal   original_draw
    nop

draw_store:
    sh    $v0,0($s1)

    addiu $s1,$s1,2
    andi  $t0,$s1,0x000F

    bne   $t0,$zero,draw_loop
    nop

    # Retorna a primeira carta para o Spoils
    lhu   $v0,-10($s1)

    lw    $ra,28($sp)
    lw    $s0,24($sp)
    lw    $s1,20($sp)

    jr    $ra
    addiu $sp,$sp,32

.org 0xB8
