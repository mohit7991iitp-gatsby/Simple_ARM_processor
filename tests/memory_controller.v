`timescale 1ns / 1ps
module memory_controller (
    input  wire        clk,           // System clock
    input  wire        rst_n,         // Active low reset
    
    // Instruction fetch interface
    input  wire [31:0] instr_addr,    // Instruction address
    output reg  [31:0] instr_data,    // Instruction data
    input  wire        instr_req,     // Instruction request
    output reg         instr_ready,   // Instruction ready
    
    // Data memory interface
    input  wire [31:0] data_addr,     // Data address
    input  wire [31:0] data_wdata,    // Write data
    output reg  [31:0] data_rdata,    // Read data
    input  wire        data_req,      // Data request
    input  wire        data_we,       // Write enable
    input  wire [3:0]  data_be,       // Byte enable
    output reg         data_ready,    // Data ready
    
    // SRAM interface
    output reg  [12:0] sram_addr,     // SRAM address
    output reg  [31:0] sram_wdata,    // SRAM write data
    input  wire [31:0] sram_rdata,    // SRAM read data
    output reg         sram_cs_n,     // SRAM chip select
    output reg         sram_we_n,     // SRAM write enable
    output reg  [3:0]  sram_be_n,     // SRAM byte enable
    input  wire        sram_ready     // SRAM ready
);




endmodule