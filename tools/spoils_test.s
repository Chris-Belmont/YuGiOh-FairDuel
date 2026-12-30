.set noreorder
.set noat
.set nomacro
.option pic0

.section .fairduel,"ax",@progbits
.balign 4

.globl draw_init
.globl browse_rewards

# Reiniciar a selecao antes de cada sorteio

draw_init:
    lui   $t0,0x8010
    j     original_draw
    sh    $zero,-6348($t0)

# Navegacao das recompensas

browse_rewards:
    lui   $t0,0x800a
    lhu   $t1,-19564($t0)
    lui   $t3,0x8010

    andi  $t1,$t1,0x5000
    beq   $t1,$zero,original_confirm
    lhu   $t2,-6346($t3)

    lhu   $t4,-6348($t3)

    addiu $t2,$t2,-1
    sltiu $t2,$t2,722
    beq   $t2,$zero,original_confirm
    andi  $t1,$t1,0x4000

    # Validar vitoria do jogador

    lb    $t6,-19616($t0)
    lb    $t7,-19615($t0)

    bgez  $t6,original_confirm
    lbu   $t6,605($gp)

    bltz  $t7,original_confirm
    nop

    bne   $t6,$zero,original_confirm
    nop

    # Selecionar carta anterior ou seguinte

    beq   $t1,$zero,previous
    addiu $t5,$t4,-1

    addiu $t5,$t4,1
    sltiu $t6,$t5,5

    bne   $t6,$zero,selected
    nop

    beq   $zero,$zero,selected
    addu  $t5,$zero,$zero

previous:
    bgez  $t5,selected
    nop

    addiu $t5,$zero,4

selected:
    sll   $t6,$t5,1
    addu  $t6,$t3,$t6

    lhu   $t2,-6346($t6)
    nop

    addiu $t6,$t2,-1
    sltiu $t6,$t6,722

    beq   $t6,$zero,original_confirm
    nop

    # Atualizar somente os campos visuais

    sh    $t5,-6348($t3)
    sh    $t2,-19656($t0)

    lui   $t3,0x801d
    j     refresh_page
    sw    $t2,22184($t3)

original_confirm:
    lui   $v0,0x800a
    j     confirm_continue
    lhu   $v0,-19560($v0)

