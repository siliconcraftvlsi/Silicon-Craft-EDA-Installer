// Silicon Craft VLSI | Simulation only. The hardware is in counter.v.
`timescale 1ns/1ps
module counter_tb #(parameter integer HALF_NS = 5);
    reg clk = 0;
    reg rst = 1;
    wire [7:0] count;

    counter dut (.clk(clk), .rst(rst), .count(count));
    always #(HALF_NS) clk = ~clk;

    task automatic check_count(input [7:0] expected);
        if (count !== expected)
            $fatal(1, "At %0t, expected %0d but saw %0d", $time, expected, count);
    endtask

    initial begin
        $timeformat(-9, 0, " ns", 0);
        if ($test$plusargs("trace")) begin
            $dumpfile("counter.vcd");
            $dumpvars(0, counter_tb);
        end

        // Sample on falling edges after the rising-edge updates have settled.
        @(negedge clk);
        check_count(0);
        rst = 0;

        for (int n = 1; n <= 255; n++) begin
            @(negedge clk);
            check_count(n[7:0]);
        end

        @(negedge clk);
        check_count(0);  // 255 + 1 wraps to zero in eight bits.
        @(negedge clk);
        check_count(1);

        // A synchronous reset must wait for the next rising edge.
        rst = 1;
        #2;
        check_count(1);
        @(negedge clk);
        check_count(0);

        $display("PASS: count sequence, 255-to-0 rollover and synchronous reset");
        $finish;
    end
endmodule
