# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles


async def pulse_sample(dut):
    # SAMPLE is uio_in[7]
    dut.uio_in.value = int(dut.uio_in.value) | (1 << 7)
    await ClockCycles(dut.clk, 1)
    dut.uio_in.value = int(dut.uio_in.value) & ~(1 << 7)


@cocotb.test()
async def test_project(dut):

    dut._log.info("Start")

    # 100 KHz clock
    clock = Clock(dut.clk, 10, unit="us")
    cocotb.start_soon(clock.start())

    # ------------------------------------------------------------
    # Reset
    # ------------------------------------------------------------
    dut._log.info("Reset")

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    await ClockCycles(dut.clk, 10)

    dut.rst_n.value = 1

    # ------------------------------------------------------------
    # CASE 1: Correct key
    # ------------------------------------------------------------
    dut._log.info("CASE 1: Correct key")

    # max value = 20
    dut.ui_in.value = 20

    # key = 2'b10 on uio[6:5]
    dut.uio_in.value = (2 << 5)

    for i in range(8):

        await ClockCycles(dut.clk, 4 + i)

        await pulse_sample(dut)

        await ClockCycles(dut.clk, 1)

        generated = int(dut.uio_out.value) & 0x1F

        dut._log.info(
            f"Correct key sample {i}: "
            f"lfsr={int(dut.lfsr.value)} "
            f"sampled={int(dut.sampled.value)} "
            f"generated={generated}"
        )

        # output must be within range
        assert 0 <= generated <= 20

    # ------------------------------------------------------------
    # CASE 2: Wrong key
    # ------------------------------------------------------------
    dut._log.info("CASE 2: Wrong key / drain to zero")

    # wrong key
    dut.uio_in.value = 0

    observed = []

    for i in range(10):

        await ClockCycles(dut.clk, 2)

        await pulse_sample(dut)

        await ClockCycles(dut.clk, 1)

        generated = int(dut.uio_out.value) & 0x1F

        observed.append(generated)

        dut._log.info(
            f"Wrong key sample {i}: "
            f"lfsr={int(dut.lfsr.value)} "
            f"sampled={int(dut.sampled.value)} "
            f"generated={generated}"
        )

    # eventually the poisoned LFSR should collapse to zero
    assert observed[-1] == 0

    # ------------------------------------------------------------
    # CASE 3: Recovery after reset
    # ------------------------------------------------------------
    dut._log.info("CASE 3: Recovery after reset")

    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1

    # correct key again
    dut.uio_in.value = (2 << 5)

    dut.ui_in.value = 9

    await ClockCycles(dut.clk, 6)

    await pulse_sample(dut)

    await ClockCycles(dut.clk, 1)

    generated = int(dut.uio_out.value) & 0x1F

    dut._log.info(
        f"Recovered: "
        f"lfsr={int(dut.lfsr.value)} "
        f"sampled={int(dut.sampled.value)} "
        f"generated={generated}"
    )

    assert 0 <= generated <= 9

    dut._log.info("TEST PASSED")
