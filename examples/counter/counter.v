// Silicon Craft VLSI · SKY130 OpenLane 2 demonstration
module counter (
    input  wire       clk,
    input  wire       rst,
    output reg  [7:0] count
);
    always @(posedge clk) begin
        if (rst)
            count <= 0;
        else
            count <= count + 1'b1;
    end
endmodule
