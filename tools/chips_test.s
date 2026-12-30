.set noreorder
.set noat
.set nomacro
.option pic0

.section .fairduel,"ax",@progbits
.balign 4

.globl fair_chips

fair_chips:
    lui   $t0,0x8010

    sltiu $t1,$v1,6
    beq   $t1,$zero,continue
    addu  $t0,$t0,$v1

    lbu   $v1,-6112($t0)

continue:
    j     original_continue
    lw    $v0,1504($a0)

# Tabela de recompensas
#      -, D,  C,  B,  A,   S
.byte  0,10,25,50,75,100,0,0

