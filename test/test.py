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

    # Reset
    dut._log.info("Reset")

    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0

    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)

    # CASE 1: Correct key
    dut._log.info("CASE 1: Correct key")

    dut.ui_in.value = 20          # max value = 20
    dut.uio_in.value = (2 << 5)   # key = 2'b10 on uio[6:5]

    for i in range(8):
        await ClockCycles(dut.clk, 4 + i)
        await pulse_sample(dut)
        await ClockCycles(dut.clk, 1)

        generated = int(dut.uio_out.value) & 0x1F
        seg = int(dut.uo_out.value) & 0x7F

        dut._log.info(
            f"Correct key sample {i}: generated={generated}, seg=0b{seg:07b}"
        )

        assert 0 <= generated <= 20

    # CASE 2: Wrong key
    dut._log.info("CASE 2: Wrong key / drain to zero")

    dut.uio_in.value = 0

    observed = []

    for i in range(12):
        await ClockCycles(dut.clk, 2)
        await pulse_sample(dut)
        await ClockCycles(dut.clk, 1)

        generated = int(dut.uio_out.value) & 0x1F
        seg = int(dut.uo_out.value) & 0x7F

        observed.append(generated)

        dut._log.info(
            f"Wrong key sample {i}: generated={generated}, seg=0b{seg:07b}"
        )

    assert observed[-1] == 0

    # CASE 3: Recovery after reset
    dut._log.info("CASE 3: Recovery after reset")

    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 5)
    dut.rst_n.value = 1
    await ClockCycles(dut.clk, 2)

    dut.uio_in.value = (2 << 5)   # correct key again
    dut.ui_in.value = 9

    await ClockCycles(dut.clk, 6)
    await pulse_sample(dut)
    await ClockCycles(dut.clk, 1)

    generated = int(dut.uio_out.value) & 0x1F
    seg = int(dut.uo_out.value) & 0x7F

    dut._log.info(
        f"Recovered: generated={generated}, seg=0b{seg:07b}"
    )

    assert 0 <= generated <= 9

    dut._log.info("TEST PASSED")
