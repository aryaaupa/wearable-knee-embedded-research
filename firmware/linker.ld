/* Common compiler envelope, not a complete MSPM0 or Cortex-M4 board script.
 * Equal capacities isolate ISA/build differences; no hardware runtime implied. */
ENTRY(_start)
MEMORY {
    FLASH(rx) : ORIGIN = 0x00000000, LENGTH = 128K
    RAM(rwx) : ORIGIN = 0x20000000, LENGTH = 32K
}
SECTIONS {
    .vectors : { KEEP(*(.vectors)) } >FLASH
    .text : { *(.text*) *(.rodata*) } >FLASH
    .ARM.exidx : { *(.ARM.exidx*) } >FLASH
    .data : { *(.data*) } >RAM AT>FLASH
    .bss (NOLOAD) : { *(.bss*) *(COMMON) } >RAM
    /DISCARD/ : { *(.comment) *(.note*) }
}
