# ============================================================================
# ISXMPL4320ex8
# IS4320 I2C Modbus RTU Master IC - Raspberry Pi example of all the Function
# Codes, in Python
#
# The main loop executes one example of each Function Code, one after the other:
#
#   FC 1:  Read Coils                 10, 11, and 12
#   FC 2:  Read Discrete Inputs       10, 11, and 12
#   FC 3:  Read Holding Registers     10, 11, and 12
#   FC 4:  Read Input Registers       10, 11, and 12
#   FC 5:  Write Single Coil          10
#   FC 6:  Write Single Register      10
#   FC 15: Write Multiple Coils       10, 11, and 12
#   FC 16: Write Multiple Registers   10, 11, and 12
#
# FC 5 and FC 6 need Chip Revision 1 (December 2026) or later: see register 5,
# CFG_CHIP_REV. Older chips give RES_STATUS = 6 (REQ_FC Error).
#
# Hardware: Raspberry Pi + Kappa4320Rasp, with this jumper:
#   I2C Speed Selector: 100 kHz.
#
# You need a Modbus Slave with this configuration:
#   Slave Address 27, 19200 baud, Even parity, 1 Stop bit.
# If you use pyModSlave, set "Start Addr" to 10 in its four tables (Coils,
# Discrete Inputs, Input Registers, and Holding Registers).
#
# Before the first run:
#   1. Enable the I2C: sudo raspi-config, Interface Options, I2C.
#   2. Install the I2C library: sudo apt install python3-smbus2
#
# Run it:
#   python3 ISXMPL4320ex8.py
#
# The result of each example is printed on the terminal. Press Ctrl+C to stop.
#
# More info:
#   IS4320:        https://www.inacks.com/is4320
#   Kappa4320Rasp: https://www.inacks.com/kappa4320rasp
#   This project:  https://github.com/inacks/ISXMPL4320ex8
# ============================================================================

import time
from smbus2 import SMBus, i2c_msg

IS4320_ADDRESS = 0x14  # I2C address of the IS4320

# IS4320 registers:
CFG_MBBDR    = 0
CFG_MBPAR    = 1
CFG_MBSTP    = 2
REQ_EXECUTE  = 6
REQ_SLAVE    = 7
REQ_FC       = 8
REQ_STARTING = 9
REQ_QTY      = 10
REQ_DATA1    = 11
REQ_DATA2    = 12
REQ_DATA3    = 13
RES_STATUS   = 138
RES_DATA1    = 139
RES_DATA2    = 140
RES_DATA3    = 141

bus = SMBus(1)  # I2C bus 1 of the Raspberry Pi: SDA is pin 3, SCL is pin 5


# Writes one register of the IS4320:
def write_IS4320_register(register_address, value):
    message = i2c_msg.write(IS4320_ADDRESS, [
        (register_address >> 8) & 0xFF,  # Register address, high byte
        register_address & 0xFF,         # Register address, low byte
        (value >> 8) & 0xFF,             # Data, high byte
        value & 0xFF                     # Data, low byte
    ])
    bus.i2c_rdwr(message)


# Reads one register of the IS4320:
def read_IS4320_register(register_address):
    address = i2c_msg.write(IS4320_ADDRESS, [
        (register_address >> 8) & 0xFF,  # Register address, high byte
        register_address & 0xFF          # Register address, low byte
    ])
    data = i2c_msg.read(IS4320_ADDRESS, 2)  # One register is 2 bytes

    while True:
        try:
            bus.i2c_rdwr(address, data)  # Write, repeated start, and read
            break
        except IOError:
            # The IS4320 holds the I2C (clock stretching) until the Response
            # or the timeout. If the Raspberry Pi stops waiting before that,
            # it gives an I2C error. This is normal: read again.
            pass

    high_byte, low_byte = list(data)
    return (high_byte << 8) | low_byte


# Prints the meaning of the RES_STATUS register:
def print_status(status):
    meaning = {
        2:   "OK, Sent and Received",
        3:   "Timeout, the Modbus Slave did not answer",
        4:   "Broadcast Sent",
        5:   "REQ_SLAVE Error",
        6:   "REQ_FC Error",
        7:   "REQ_QTY Error",
        8:   "Frame Error",
        201: "Modbus Exception 1: Illegal Function",
        202: "Modbus Exception 2: Illegal Data Address",
        203: "Modbus Exception 3: Illegal Data Value",
        204: "Modbus Exception 4: Server Device Failure"
    }
    print("RES_STATUS =", status, "(" + meaning.get(status, "Unknown") + ")")


# Configure the Modbus communication to match the Modbus Slave:
write_IS4320_register(CFG_MBBDR, 113)  # 19200 baud
write_IS4320_register(CFG_MBPAR, 122)  # Even parity
write_IS4320_register(CFG_MBSTP, 131)  # 1 Stop bit


while True:

    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 1: Read Coils
    # Reads the Coils 10, 11, and 12 from the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC1: Read Coils")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 1)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Coil to read
    write_IS4320_register(REQ_QTY, 3)        # Quantity of Coils

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result.
    #    The IS4320 holds this I2C read until the Response or the timeout:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    # 5. Read the data. The first Coil is the Bit 15:
    if status == 2:
        data = read_IS4320_register(RES_DATA1)
        print("Coil 10 =", (data >> 15) & 1)
        print("Coil 11 =", (data >> 14) & 1)
        print("Coil 12 =", (data >> 13) & 1)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 2: Read Discrete Inputs
    # Reads the Discrete Inputs 10, 11, and 12 from the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC2: Read Discrete Inputs")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 2)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Discrete Input to read
    write_IS4320_register(REQ_QTY, 3)        # Quantity of Discrete Inputs

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    # 5. Read the data. The first Discrete Input is the Bit 15:
    if status == 2:
        data = read_IS4320_register(RES_DATA1)
        print("Discrete Input 10 =", (data >> 15) & 1)
        print("Discrete Input 11 =", (data >> 14) & 1)
        print("Discrete Input 12 =", (data >> 13) & 1)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 3: Read Holding Registers
    # Reads the Holding Registers 10, 11, and 12 from the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC3: Read Holding Registers")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 3)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Holding Register to read
    write_IS4320_register(REQ_QTY, 3)        # Quantity of registers

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    # 5. Read the data:
    if status == 2:
        data = read_IS4320_register(RES_DATA1)
        print("Holding Register 10 =", data)
        data = read_IS4320_register(RES_DATA2)
        print("Holding Register 11 =", data)
        data = read_IS4320_register(RES_DATA3)
        print("Holding Register 12 =", data)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 4: Read Input Registers
    # Reads the Input Registers 10, 11, and 12 from the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC4: Read Input Registers")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 4)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Input Register to read
    write_IS4320_register(REQ_QTY, 3)        # Quantity of registers

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    # 5. Read the data:
    if status == 2:
        data = read_IS4320_register(RES_DATA1)
        print("Input Register 10 =", data)
        data = read_IS4320_register(RES_DATA2)
        print("Input Register 11 =", data)
        data = read_IS4320_register(RES_DATA3)
        print("Input Register 12 =", data)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 5: Write Single Coil
    # Writes the Coil 10 of the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC5: Write Single Coil")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 5)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # Coil to write
    write_IS4320_register(REQ_QTY, 1)        # Quantity of Coils (always 1)
    write_IS4320_register(REQ_DATA1, 1)      # Value for Coil 10: 1 = ON, 0 = OFF

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 6: Write Single Register
    # Writes the Holding Register 10 of the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC6: Write Single Register")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 6)         # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # Holding Register to write
    write_IS4320_register(REQ_QTY, 1)        # Quantity of registers (always 1)
    write_IS4320_register(REQ_DATA1, 500)    # Value for Holding Register 10

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 15: Write Multiple Coils
    # Writes the Coils 10, 11, and 12 of the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC15: Write Multiple Coils")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 15)        # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Coil to write
    write_IS4320_register(REQ_QTY, 3)        # Quantity of Coils

    # Values for the Coils: 1 = ON, 0 = OFF. The first Coil is the Bit 15:
    data = 0
    data |= 1 << 15  # Value for Coil 10
    data |= 1 << 14  # Value for Coil 11
    data |= 0 << 13  # Value for Coil 12
    write_IS4320_register(REQ_DATA1, data)

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    time.sleep(1)


    # ========================================================================
    # EXAMPLE OF THE FUNCTION CODE 16: Write Multiple Registers
    # Writes the Holding Registers 10, 11, and 12 of the Modbus Slave 27.
    # ========================================================================
    print()
    print("FC16: Write Multiple Registers")

    # 1. Write the Request:
    write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
    write_IS4320_register(REQ_FC, 16)        # Function Code
    write_IS4320_register(REQ_STARTING, 10)  # First Holding Register to write
    write_IS4320_register(REQ_QTY, 3)        # Quantity of registers
    write_IS4320_register(REQ_DATA1, 500)    # Value for Holding Register 10
    write_IS4320_register(REQ_DATA2, 600)    # Value for Holding Register 11
    write_IS4320_register(REQ_DATA3, 700)    # Value for Holding Register 12

    # 2. Execute the Request:
    write_IS4320_register(REQ_EXECUTE, 1)

    # 3 and 4. Wait for the Response and read the result:
    status = read_IS4320_register(RES_STATUS)
    print_status(status)

    time.sleep(1)
