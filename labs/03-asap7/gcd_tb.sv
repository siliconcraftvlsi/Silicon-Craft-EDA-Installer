// Silicon Craft VLSI | Simulation only. Checks the OpenROAD Flow Scripts gcd.v.
`timescale 1ns/1ps
module gcd_tb;
    reg         clk = 0, reset = 1;
    reg         req_val = 0, resp_rdy = 0;
    reg  [31:0] req_msg = 0;
    wire        req_rdy, resp_val;
    wire [15:0] resp_msg;

    gcd dut (.clk(clk), .reset(reset),
             .req_msg(req_msg), .req_val(req_val), .req_rdy(req_rdy),
             .resp_msg(resp_msg), .resp_val(resp_val), .resp_rdy(resp_rdy));
    always #5 clk = ~clk;

    // Euclid's method in software gives the expected answer.
    function automatic [15:0] model(input [15:0] x, input [15:0] y);
        reg [15:0] r;
        while (y != 0) begin
            r = x % y;
            x = y;
            y = r;
        end
        return x;
    endfunction

    localparam integer MAX_WAIT = 100000;

    task automatic run(input [15:0] a, input [15:0] b);
        int waited = 0;
        int cycles = 0;
        @(negedge clk);
        req_msg = {a, b};
        req_val = 1;
        @(posedge clk);
        while (req_rdy !== 1'b1) begin
            if (req_rdy !== 1'b0) $fatal(1, "Unknown req_rdy for %0d, %0d", a, b);
            if (++waited >= MAX_WAIT) $fatal(1, "Request timeout for %0d, %0d", a, b);
            @(posedge clk);
        end
        @(negedge clk);
        req_val = 0;
        while (resp_val !== 1'b1) begin
            if (resp_val !== 1'b0) $fatal(1, "Unknown resp_val for %0d, %0d", a, b);
            if (cycles >= MAX_WAIT) $fatal(1, "Response timeout for %0d, %0d", a, b);
            @(negedge clk);
            cycles++;
        end
        resp_rdy = 1;
        @(posedge clk);              // Check the value on the actual transfer edge.
        if (resp_val !== 1'b1) $fatal(1, "Response lost before acceptance");
        if (resp_msg !== model(a, b))
            $fatal(1, "gcd(%0d, %0d) gave %0d", a, b, resp_msg);
        $display("gcd(%0d, %0d) = %0d after %0d cycles", a, b, resp_msg, cycles);
        @(negedge clk);
        resp_rdy = 0;
    endtask

    initial begin
        if ($test$plusargs("trace")) begin
            $dumpfile("gcd.vcd");
            $dumpvars(0, gcd_tb);
        end
        repeat (2) @(negedge clk);
        reset = 0;
        run(12, 8);
        run(15, 5);
        run(7, 13);
        run(270, 192);
        run(9, 0);
        $display("PASS: five GCD requests");
        $finish;
    end
endmodule
