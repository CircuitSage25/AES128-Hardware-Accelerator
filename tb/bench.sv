`timescale 1ns/1ps
module bench;
    reg clk = 0;
    reg reset;
    reg start;
    reg [127:0] key;
    reg [127:0] plaintext;
    wire busy;
    wire done;
    wire [3:0] round_number;
    wire [127:0] ciphertext;

    aes128 dut(clk, reset, start, key, plaintext,
        busy, done, round_number, ciphertext);
    wire [133:0] observed = {busy, done, round_number, ciphertext};
    reg [133:0] expected;
    integer fd, fields;
    integer cycle = 0;
    always @(posedge clk) cycle <= cycle + 1;
    always #5 clk = ~clk;
    initial begin
        fd = $fopen("build/vectors.txt", "r");
        if (fd == 0) $fatal(1,"Cannot open vector file");
        if ($test$plusargs("trace")) begin
            $dumpfile("build/trace.vcd");
            $dumpvars(1, bench);
        end
        while (!$feof(fd)) begin
            fields = $fscanf(fd, "%h %h %h %h %h\n",
                             reset, start, key, plaintext, expected);
            if (fields != 5) $fatal(1,"Malformed vector at cycle %0d", cycle);
            @(posedge clk); #1;
            if (observed !== expected)
                $fatal(1, "Mismatch cycle=%0d expected=%h actual=%h", cycle, expected, observed);
            @(negedge clk);
        end
        $fclose(fd);
        if (cycle == 0) $fatal(1, "No vectors");
        $display("PASS %0d cycles, 134 output bits checked on every edge", cycle);
        $finish;
    end
endmodule
