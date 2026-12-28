CROSS_COMPILE ?= aarch64-linux-gnu-
CC := $(CROSS_COMPILE)gcc
READELF := $(CROSS_COMPILE)readelf

BUILD_DIR := build/arm64
KERNEL_ELF := $(BUILD_DIR)/qeltrion-arm64.elf
KERNEL_MAP := $(BUILD_DIR)/qeltrion-arm64.map

COMMON_FLAGS := -O2 -Wall -Wextra -Werror -Wpedantic \
    -ffreestanding -fno-builtin -fno-stack-protector \
    -fno-pic -fno-pie -fno-unwind-tables \
    -fno-asynchronous-unwind-tables -mgeneral-regs-only \
    -mcpu=cortex-a57

CFLAGS := $(COMMON_FLAGS) -std=c11
ASFLAGS := $(COMMON_FLAGS)
LDFLAGS := -nostdlib -static -no-pie \
    -Wl,-T,kernel/arch/arm64/boot/linker.ld \
    -Wl,-Map,$(KERNEL_MAP) \
    -Wl,--build-id=none

OBJECTS := $(BUILD_DIR)/entry.o $(BUILD_DIR)/main.o

.PHONY: all arm64 clean inspect

all: arm64

arm64: $(KERNEL_ELF)

$(BUILD_DIR):
	mkdir -p $@

$(BUILD_DIR)/entry.o: kernel/arch/arm64/boot/entry.S | $(BUILD_DIR)
	$(CC) $(ASFLAGS) -c $< -o $@

$(BUILD_DIR)/main.o: kernel/core/main.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(KERNEL_ELF): $(OBJECTS) kernel/arch/arm64/boot/linker.ld
	$(CC) $(COMMON_FLAGS) $(LDFLAGS) -o $@ $(OBJECTS)

inspect: $(KERNEL_ELF)
	$(READELF) -h $(KERNEL_ELF)
	$(READELF) -l $(KERNEL_ELF)

clean:
	rm -rf $(BUILD_DIR)
