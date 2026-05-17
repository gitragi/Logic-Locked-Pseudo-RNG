/*
 * Copyright (c) 2024 Your Name
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_gitragi_rng (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);
wire [4:0] max_value; // maximum value that can be generated (0-31)
wire sample;
wire [1:0] key; // 2-bit key for logic locking
reg [4:0] sampled;
reg [4:0] lfsr;
reg [6:0] disp_segment;

wire feedback;
wire [4:0] generated_number;
wire [4:0] mod10;
wire [3:0] last_digit;

localparam [1:0] CORRECT_KEY = 2'b10;

assign max_value = ui_in[4:0];
assign sample = uio_in[7];
assign key = uio_in[6:5];

assign feedback = lfsr[4] ^ lfsr[2];
   
always @(posedge clk or negedge rst_n) begin
    if(!rst_n)
        lfsr <= 5'b00001;
    else
        begin
        if(key==CORRECT_KEY)
            lfsr <= {lfsr[3:0], feedback};
        else
            lfsr <= {lfsr[3:0], 1'b0};
        end
end

always @(posedge clk or negedge rst_n) begin
    if(!rst_n)
        sampled <= 5'b00001;
    else if(sample)
        begin
        sampled <= lfsr;
        end
end

assign generated_number = (max_value==0) ? 0 : (sampled % (max_value + 1));
assign mod10 = generated_number % 4'd10;
assign last_digit = mod10[3:0];

always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        disp_segment <= 7'b0000000;
    else begin
        case (last_digit)
            4'd0: disp_segment <= 7'b1111110;
            4'd1: disp_segment <= 7'b0110000;
            4'd2: disp_segment <= 7'b1101101;
            4'd3: disp_segment <= 7'b1111001;
            4'd4: disp_segment <= 7'b0110011;
            4'd5: disp_segment <= 7'b1011011;
            4'd6: disp_segment <= 7'b1011111;
            4'd7: disp_segment <= 7'b1110000;
            4'd8: disp_segment <= 7'b1111111;
            4'd9: disp_segment <= 7'b1111011;
            default: disp_segment <= 7'b0000000;
        endcase
    end
end


  // All output pins must be assigned. If not used, assign to 0.
  assign uo_out[6:0] = disp_segment;
  assign uo_out[7]   = 1'b0;
  
  assign uio_out[4:0] = generated_number;
  assign uio_out[7:5] = 3'b000;
  
  assign uio_oe[4:0]  = 5'b11111;
  assign uio_oe[7:5]  = 3'b000;

  // List all unused inputs to prevent warnings
  wire _unused = &{ena, ui_in[7:5], uio_in[4:0], 1'b0};

endmodule
