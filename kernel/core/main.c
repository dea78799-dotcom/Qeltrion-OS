#include <stdint.h>

#define QELTRION_PL011_BASE       ((uintptr_t)0x09000000U)
#define QELTRION_UARTDR           (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x00U))
#define QELTRION_UARTFR           (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x18U))
#define QELTRION_UARTIBRD         (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x24U))
#define QELTRION_UARTFBRD         (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x28U))
#define QELTRION_UARTLCRH         (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x2CU))
#define QELTRION_UARTCR           (*(volatile uint32_t *)(QELTRION_PL011_BASE + 0x30U))
#define QELTRION_UARTFR_TXFF      (1U << 5)

static void qeltrion_uart_init(void)
{
    QELTRION_UARTCR = 0U;
    QELTRION_UARTIBRD = 13U;
    QELTRION_UARTFBRD = 1U;
    QELTRION_UARTLCRH = (3U << 5);
    QELTRION_UARTCR = (1U << 0) | (1U << 8) | (1U << 9);
}

static void qeltrion_uart_putc(char value)
{
    while ((QELTRION_UARTFR & QELTRION_UARTFR_TXFF) != 0U)
    {
    }

    QELTRION_UARTDR = (uint32_t)(unsigned char)value;
}

static void qeltrion_uart_write(const char *message)
{
    while (*message != '\0')
    {
        if (*message == '\n')
        {
            qeltrion_uart_putc('\r');
        }

        qeltrion_uart_putc(*message);
        ++message;
    }
}

void qeltrion_kernel_main(uintptr_t boot_argument)
{
    qeltrion_uart_init();

    qeltrion_uart_write("\nQeltrion ARM64 microkernel bring-up\n");

    if (fdt_address != 0U)
    {
        qeltrion_uart_write("Qeltrion: device-tree pointer received\n");
    }
    else
    {
        qeltrion_uart_write("Qeltrion: device-tree pointer missing\n");
    }

    qeltrion_uart_write("QELTRION_BOOT_OK\n");
}
