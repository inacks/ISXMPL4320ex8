# Raspberry Pi Modbus RTU Master example with the IS4320

This Python project for the Raspberry Pi shows how to use eight Modbus Function Codes with the [IS4320](https://www.inacks.com/is4320), an I2C Modbus RTU Master chip.

The main loop runs one example of each Function Code, one after the other, and prints the result on the terminal:

| Function Code | Name | What the example does |
|---|---|---|
| [FC 1](#fc-1-read-coils) | Read Coils | Reads coils 10, 11, and 12 |
| [FC 2](#fc-2-read-discrete-inputs) | Read Discrete Inputs | Reads discrete inputs 10, 11, and 12 |
| [FC 3](#fc-3-read-holding-registers) | Read Holding Registers | Reads holding registers 10, 11, and 12 |
| [FC 4](#fc-4-read-input-registers) | Read Input Registers | Reads input registers 10, 11, and 12 |
| [FC 5](#fc-5-write-single-coil) | Write Single Coil | Writes coil 10 |
| [FC 6](#fc-6-write-single-register) | Write Single Register | Writes holding register 10 |
| [FC 15](#fc-15-write-multiple-coils) | Write Multiple Coils | Writes coils 10, 11, and 12 |
| [FC 16](#fc-16-write-multiple-registers) | Write Multiple Registers | Writes holding registers 10, 11, and 12 |

FC 5 and FC 6 need **Chip Revision 1** (December 2026) or later. To know the revision of your chip, read its register 5 (`CFG_CHIP_REV`). With an older chip, these two examples print `RES_STATUS = 6 (REQ_FC Error)`.

No INACKS library is needed, only the Python library `smbus2`.

---

## How It Works

The Raspberry Pi writes and reads a few I2C registers of the IS4320. The IS4320 does the Modbus RTU part: it builds the frame, sends it to the Modbus Slave, waits for the Response and checks it.

All the examples follow the same steps:

1. **Write the Request:** the Slave address, the Function Code, the first address and the quantity. The write examples also write the data.
2. **Execute the Request:** write 1 to `REQ_EXECUTE`.
3. **Wait for the Response:** read `RES_STATUS`. The IS4320 holds this I2C read (clock stretching) until the Response arrives or the timeout ends. If the Raspberry Pi stops waiting before that, it gives an I2C error and the example reads again.
4. **Read the result:** 2 means that the Modbus Slave received the Request and answered.
5. **Read the data** from the `RES_DATA` registers, in the read examples.

This is the code to read three holding registers:

```python
# 1. Write the Request:
write_IS4320_register(REQ_SLAVE, 27)     # Modbus Slave Address
write_IS4320_register(REQ_FC, 3)         # Function Code
write_IS4320_register(REQ_STARTING, 10)  # First Holding Register to read
write_IS4320_register(REQ_QTY, 3)        # Quantity of registers

# 2. Execute the Request:
write_IS4320_register(REQ_EXECUTE, 1)

# 3 and 4. Wait for the Response and read the result:
status = read_IS4320_register(RES_STATUS)

# 5. Read the data:
if status == 2:
    data = read_IS4320_register(RES_DATA1)  # Holding Register 10
    data = read_IS4320_register(RES_DATA2)  # Holding Register 11
    data = read_IS4320_register(RES_DATA3)  # Holding Register 12
```

---

## Hardware Setup

- **Raspberry Pi** with the 40-pin header
- **[Kappa4320Rasp](https://www.inacks.com/kappa4320rasp)**, the evaluation board of the IS4320. It is a Raspberry Pi HAT with an RS485 interface and plugs directly into the Raspberry Pi.
- **A Modbus RTU Slave** on RS485. It can be a real device, or a PC with a USB to RS485 adapter and the [pyModSlave](https://sourceforge.net/projects/pymodslave/) software.

Jumper of the Kappa4320Rasp:

- **I2C Speed Selector:** 100 kHz

Set the jumper before you power the board. Connect the Modbus Slave to one of the two RJ45 connectors: pin 5 is A, pin 4 is B and pin 8 is Common. These connectors are for RS485 only, do not connect them to an Ethernet network.

The write examples change coils 10 to 12 and holding registers 10 to 12 of the Slave. Check what they do before you use a real device.

---

## How to Test It

1. Configure the Modbus Slave with these values:

   | Setting | Value |
   |---|---|
   | Slave Address | 27 |
   | Baud Rate | 19200 |
   | Parity | Even |
   | Stop Bits | 1 |

   In pyModSlave, also set **Start Addr** to 10 in the four tables: Coils, Discrete Inputs, Input Registers and Holding Registers.

2. Enable the I2C of the Raspberry Pi: run `sudo raspi-config` and select **Interface Options**, **I2C**.
3. Install the I2C library:

   ```
   sudo apt install python3-smbus2
   ```

4. Download `ISXMPL4320ex8.py` to the Raspberry Pi and run it:

   ```
   python3 ISXMPL4320ex8.py
   ```

   This is the output of the FC 3 example. In the first pass it prints the values that your Slave has; then the FC 16 example writes 500, 600 and 700, and the next passes read them:

   ```
   FC3: Read Holding Registers
   RES_STATUS = 2 (OK, Sent and Received)
   Holding Register 10 = 500
   Holding Register 11 = 600
   Holding Register 12 = 700
   ```

If something is wrong, the example prints the reason. For example, `RES_STATUS = 3` means that the Modbus Slave did not answer: check the wiring and the settings of the Slave.

If Python stops with `FileNotFoundError`, the I2C of the Raspberry Pi is not enabled. If it stops with `OSError: [Errno 121] Remote I/O error`, the IS4320 does not answer on the I2C: check that the board is well plugged in and that its I2C Speed Selector is at 100 kHz.

---

## The Eight Examples

Each drawing shows the registers that the Raspberry Pi writes and reads, and the Modbus frames that the Slave receives and transmits. The frames are in decimal, and their last two bytes are the CRC.

### FC 1: Read Coils

<img src="images/Evadrw0216A-FC1%20Read%20Coils%20example%20Raspberry%20Pi.svg" alt="FC 1 Read Coils: sequence example to read coils 10, 11, and 12 from the Modbus slave device 27 with the IS4320" width="100%">

### FC 2: Read Discrete Inputs

<img src="images/Evadrw0217A-FC2%20Read%20Discrete%20Inputs%20example%20Raspberry%20Pi.svg" alt="FC 2 Read Discrete Inputs: sequence example to read discrete inputs 10, 11, and 12 from the Modbus slave device 27 with the IS4320" width="100%">

### FC 3: Read Holding Registers

<img src="images/Evadrw0218A-FC3%20Read%20Holding%20Registers%20example%20Raspberry%20Pi.svg" alt="FC 3 Read Holding Registers: sequence example to read holding registers 10, 11, and 12 from the Modbus slave device 27 with the IS4320" width="100%">

### FC 4: Read Input Registers

<img src="images/Evadrw0219A-FC4%20Read%20Input%20Registers%20example%20Raspberry%20Pi.svg" alt="FC 4 Read Input Registers: sequence example to read input registers 10, 11, and 12 from the Modbus slave device 27 with the IS4320" width="100%">

### FC 5: Write Single Coil

<img src="images/Evadrw0220A-FC5%20Write%20Single%20Coil%20example%20Raspberry%20Pi.svg" alt="FC 5 Write Single Coil: sequence example to write coil 10 of the Modbus slave device 27 with the IS4320" width="100%">

### FC 6: Write Single Register

<img src="images/Evadrw0221A-FC6%20Write%20Single%20Register%20example%20Raspberry%20Pi.svg" alt="FC 6 Write Single Register: sequence example to write holding register 10 of the Modbus slave device 27 with the IS4320" width="100%">

### FC 15: Write Multiple Coils

<img src="images/Evadrw0222A-FC15%20Write%20Multiple%20Coils%20example%20Raspberry%20Pi.svg" alt="FC 15 Write Multiple Coils: sequence example to write coils 10, 11, and 12 of the Modbus slave device 27 with the IS4320" width="100%">

### FC 16: Write Multiple Registers

<img src="images/Evadrw0223A-FC16%20Write%20Multiple%20Registers%20example%20Raspberry%20Pi.svg" alt="FC 16 Write Multiple Registers: sequence example to write holding registers 10, 11, and 12 of the Modbus slave device 27 with the IS4320" width="100%">

---

## More Info

- [IS4320 product page](https://www.inacks.com/is4320): datasheet (ISDOC141) and purchase
- [Kappa4320Rasp product page](https://www.inacks.com/kappa4320rasp): evaluation board and purchase
- [INACKS website](https://www.inacks.com)
