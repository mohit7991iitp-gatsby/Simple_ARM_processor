from __future__ import annotations

import os
import random
from pathlib import Path

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly
from cocotb_tools.runner import get_runner

LANGUAGE = os.getenv("HDL_TOPLEVEL_LANG", "verilog").lower().strip()

async def reset_dut(dut):
    dut.rst_n.value = 0
    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

@cocotb.test()
async def memory_controller_full_test(dut):
    """Test Instruction Read, Data Write, and Data Read operations"""

    # Initial values
    dut.instr_req.value = 0
    dut.instr_addr.value = 0
    dut.data_req.value = 0
    dut.data_addr.value = 0
    dut.data_wdata.value = 0
    dut.data_we.value = 0
    dut.data_be.value = 0
    dut.sram_ready.value = 0
    dut.sram_rdata.value = 0

    clock = Clock(dut.clk, 10, unit="ns")
    cocotb.start_soon(clock.start())

    await reset_dut(dut)

    # --- 1. Test Instruction Read ---
    # Target address in INSTR range: 0x0004 (Word aligned 13'h0001)
    instr_addr = 0x0004 
    dut.instr_addr.value = instr_addr
    dut.instr_req.value = 1
    
    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)
    # Check if SRAM signals are correct
    #assert dut.sram_ready.value == 1, "SRAM ready not asserted for Instr Read"
    assert dut.sram_cs_n.value == 0, "SRAM CS not asserted for Instr Read"
    assert dut.sram_addr.value == (instr_addr >> 2), "SRAM address mismatch"
    
    # Simulate SRAM responding
    dut.sram_rdata.value = 0xDEADBEEF
    dut.sram_ready.value = 1
    await RisingEdge(dut.clk)
    
    assert dut.instr_ready.value == 1, "Instruction ready not asserted"
    assert dut.instr_data.value == 0xDEADBEEF, "Instruction data mismatch"
    
    dut.instr_req.value = 0
    dut.sram_ready.value = 0
    await RisingEdge(dut.clk)

    # --- 2. Test Data Write ---
    # Target address in DATA range: 0x4000 (Maps to sram_addr 0x1000)
    data_addr = 0x4000 
    write_val = 0xCAFEBABE
    dut.data_addr.value = data_addr
    dut.data_wdata.value = write_val
    dut.data_we.value = 1
    dut.data_be.value = 0xF # All bytes
    dut.data_req.value = 1

    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)
    assert dut.sram_we_n.value == 0, "SRAM WE not asserted for Data Write"
    assert dut.sram_wdata.value == write_val, "SRAM write data mismatch"

    dut.sram_ready.value = 1
    await RisingEdge(dut.clk)
    assert dut.data_ready.value == 1, "Data ready not asserted for Write"

    dut.data_req.value = 0
    dut.sram_ready.value = 0
    await RisingEdge(dut.clk)

    # --- 3. Test Data Read ---
    dut.data_addr.value = data_addr
    dut.data_we.value = 0
    dut.data_req.value = 1

    await RisingEdge(dut.clk)
    dut.sram_rdata.value = 0x12345678
    dut.sram_ready.value = 1
    
    await RisingEdge(dut.clk)
    assert dut.data_rdata.value == 0x12345678, "Data read mismatch"
    assert dut.data_ready.value == 1, "Data ready not asserted for Read"

    dut.data_req.value = 0
    dut.sram_ready.value = 0
    await RisingEdge(dut.clk)

def test_memory_controller_runner():
    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent

    # Update this path to where your Verilog file actually is
    sources = [proj_path / "golden/memory_controller.v"]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="memory_controller",
        always=True
    )

    runner.test(hdl_toplevel="memory_controller", test_module="test_memory_controller_hidden")

