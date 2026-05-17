![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# Logic-Locked 5-Bit RNG with 7-Segment Display

- [Read the documentation for project](docs/info.md)

## Project Overview

This project implements a 5-bit pseudo-random number generator using a Linear Feedback Shift Register (LFSR). The design supports user-controlled sampling, configurable upper-bound for the generated number, and a simple logic-locking mechanism using a 2-bit key.

The generated random number is:
- a 5-bit output value
- and the rightmost decimal digit is shown on a 7-segment display

When the incorrect key is applied, the LFSR feedback path is poisoned and the internal state eventually drains to zero.

---

## Features

- 5-bit LFSR-based pseudo-random number generator
- User-controlled sampling
- Configurable maximum output value (0–31)
- Modulo-based bounded output generation
- 2-bit logic-locking key
- Poisoned feedback behavior under incorrect key
- 7-segment display output
- 5-bit generated number output

---

## Design Architecture

```text
LFSR -> Sample Register -> Modulo Range Limiter -> RNG Output
                                      |
                                      v
                              7-Segment Decoder
```

---

## How It Works

### LFSR Core

The random number generator is based on a 5-bit Linear Feedback Shift Register (LFSR).

The feedback bit is generated using XOR taps:

```verilog
feedback = lfsr[4] ^ lfsr[2];
```

The LFSR updates every clock cycle using:

```verilog
lfsr <= {lfsr[3:0], feedback};
```

This produces a pseudo-random sequence of states.

---

### Sampling

The LFSR continuously evolves internally.

When the `SAMPLE` input is asserted, the current LFSR value is captured into a sample register:

```verilog
sampled <= lfsr;
```

The sampled value is then used for output generation.

---

### Range Limiting

The sampled value is mapped into a user-defined range using modulo logic:

```verilog
generated_number = sampled % (max_value + 1);
```

This allows the user to select the maximum generated value between 0 and 31.

---

### Logic Locking

The design uses a 2-bit key for hardware security.

Correct key:

```text
10
```

If the correct key is applied:
- the LFSR behaves normally

If an incorrect key is applied:
- the feedback path is poisoned
- zeros are shifted into the register
- the LFSR eventually drains to zero

This causes the RNG output to collapse to zero.

---

### 7-Segment Display

The last decimal digit of the generated number is displayed on a single active-high 7-segment display.

The decoder converts values 0–9 into segment bitmaps.

---

## Pin Mapping

### Inputs

| Pin | Name | Description |
|---|---|---|
| `ui[0]` | `MAX_0` | Maximum value bit 0 |
| `ui[1]` | `MAX_1` | Maximum value bit 1 |
| `ui[2]` | `MAX_2` | Maximum value bit 2 |
| `ui[3]` | `MAX_3` | Maximum value bit 3 |
| `ui[4]` | `MAX_4` | Maximum value bit 4 |
| `uio[5]` | `KEY_0` | Logic-lock key bit 0 |
| `uio[6]` | `KEY_1` | Logic-lock key bit 1 |
| `uio[7]` | `SAMPLE` | Capture current RNG state |

---

### Outputs

| Pin | Name | Description |
|---|---|---|
| `uio[0]` | `RNG_0` | Generated number bit 0 |
| `uio[1]` | `RNG_1` | Generated number bit 1 |
| `uio[2]` | `RNG_2` | Generated number bit 2 |
| `uio[3]` | `RNG_3` | Generated number bit 3 |
| `uio[4]` | `RNG_4` | Generated number bit 4 |
| `uo[0]` | `SEG_A` | 7-segment segment A |
| `uo[1]` | `SEG_B` | 7-segment segment B |
| `uo[2]` | `SEG_C` | 7-segment segment C |
| `uo[3]` | `SEG_D` | 7-segment segment D |
| `uo[4]` | `SEG_E` | 7-segment segment E |
| `uo[5]` | `SEG_F` | 7-segment segment F |
| `uo[6]` | `SEG_G` | 7-segment segment G |

---

## Example Behavior

### Correct Key

If:
- `MAX = 20`
- `KEY = 10`

Then generated outputs remain within:

```text
0–20
```

Example sequence:

```text
7, 14, 2, 19, 5, ...
```

---

### Incorrect Key

If the wrong key is used:
- the LFSR feedback path is poisoned
- the register state eventually becomes:

```text
00000
```

At that point:
- the generated number becomes zero
- the RNG no longer behaves correctly

---

## Testing

The project includes a cocotb-based verification environment.

The testbench checks:
- reset behavior
- correct-key operation
- bounded output generation
- sample capture behavior
- wrong-key drain-to-zero behavior
- recovery after reset

To run the test:

```bash
cd test
make
```

---

## What is Tiny Tapeout?

Tiny Tapeout is an educational project that aims to make digital and analog chip design accessible by allowing small user designs to be fabricated on real silicon.

Learn more at:
https://tinytapeout.com

---

## Resources

- [Tiny Tapeout FAQ](https://tinytapeout.com/faq/)
- [Digital design lessons](https://tinytapeout.com/digital_design/)
- [Learn how semiconductors work](https://tinytapeout.com/siliwiz/)
- [Tiny Tapeout Discord](https://tinytapeout.com/discord)
- [Local hardening guide](https://www.tinytapeout.com/guides/local-hardening/)
