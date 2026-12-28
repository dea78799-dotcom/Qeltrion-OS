.section .text.boot, "ax"
.global _start
.type _start, %function

/*
 * Qeltrion ARM64 entry for the initial QEMU virt target.
 * This first milestone intentionally supports EL1 only.
 */
_start:
    msr daifset, #0xf

    mrs x19, CurrentEL
    cmp x19, #0x4
    b.ne .Lhalt

    /* Preserve the bootloader/QEMU DTB pointer from x0. */
    mov x20, x0

    /* Establish a 16-byte-aligned kernel stack. */
    adrp x1, __stack_top
    add x1, x1, :lo12:__stack_top
    mov sp, x1

    /* Clear BSS before entering C code. */
    adrp x1, __bss_start
    add x1, x1, :lo12:__bss_start
    adrp x2, __bss_end
    add x2, x2, :lo12:__bss_end

.Lclear_bss:
    cmp x1, x2
    b.hs .Lbss_done
    str xzr, [x1], #8
    b .Lclear_bss

.Lbss_done:
    mov x0, x20
    bl qeltrion_kernel_main

.Lhalt:
    msr daifset, #0xf
    wfe
    b .Lhalt

.size _start, . - _start
