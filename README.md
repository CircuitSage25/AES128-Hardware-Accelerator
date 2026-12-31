# AES-128 iterative encryption core

A synthesizable Verilog core encrypts one 128-bit block in ten round clocks after acceptance. The testbench checks the ciphertext and the timing of every transaction.

[RTL](rtl/aes128.v) · [Testbench](tb/bench.sv) · [Reference model](scripts/reference.py) · [Test log](results/summary.txt) · [CI](https://github.com/CircuitSage25/AES128-Hardware-Accelerator/actions/workflows/verify.yml)

## Architecture

```mermaid
flowchart LR
A[Plaintext and key] --> B[Initial AddRoundKey]
B --> C[State register]
C --> D[SubBytes and ShiftRows]
D --> E[MixColumns in rounds 1 to 9]
E --> F[AddRoundKey]
D -->|Round 10| F
K[Key expansion] --> F
F -->|Next round| C
F -->|Final| G[Ciphertext and done]
```

Byte zero is the most significant byte. AES state is column-major. The round logic uses the FIPS 197 substitution table, fixed row permutations, column mixing and on-the-fly key expansion. The final round skips column mixing.

Apply `plaintext` and `key` with `start` high at a rising edge where `busy` is low. Only that edge captures the inputs. A start during busy is ignored, including on the completion edge. The core pulses `done` for one cycle at edge N+10 and holds the ciphertext until a later completion or synchronous reset. A new request can be accepted at N+11. Reset clears the outputs and aborts the current request.

## Reproduce the experiment

On Ubuntu 24.04 with Python 3.12, run these commands from the repository root.

```sh
sudo apt-get update
sudo apt-get install -y python3 make g++ iverilog verilator yosys openssl
make check
```

The SystemVerilog bench checks every output bit after each rising edge in Icarus and Verilator. Yosys synthesizes a flattened netlist, which Icarus replays against the same vectors. A negative control flips one expected bit in a temporary copy and requires a mismatch at cycle four.

Local tool versions were Icarus 12.0, Verilator 5.032 and Yosys 0.52. [Generic synthesis statistics](results/synthesis.txt) count logic cells before physical mapping.

## Verification results

The first six expected blocks are fixed examples covering the FIPS 197 example, an all-zero case and four NIST SP 800-38A blocks. OpenSSL also computes the results for 128 deterministic key/block pairs. The suite tests reset during each round, changes inputs while busy and issues the next request at the earliest legal edge.

| First transaction | Hexadecimal value |
|---|---|
| Key | `000102030405060708090a0b0c0d0e0f` |
| Plaintext | `00112233445566778899aabbccddeeff` |
| Expected and observed | `69c4e0d86a7b0430d8cdb78070b4c55a` |

The first result is available ten cycles after acceptance. Peak sustained throughput is 128 bits per eleven clocks. The testbench clock only sets the simulation time scale.

The interface test holds `start` high for 22 clocks across two more blocks. It changes the inputs during busy cycles, checks the stored ciphertext for 32 idle clocks, then asserts reset with start and checks for 12 quiet clocks. The run covers 136 completed transactions across 134 distinct test cases.

<details>
<summary>Measured regression output</summary>

```text
First block 00112233445566778899aabbccddeeff -> 69c4e0d86a7b0430d8cdb78070b4c55a
6 known answers and 128 deterministic OpenSSL comparisons
10 abort positions, busy-start rejection and consecutive requests
Held start: 2 more completions, 32 idle clocks, reset priority and 12 quiet clocks
PASS 1607 cycles, 134 output bits checked on every edge
PASS Icarus RTL, Verilator and synthesized netlist agree
```

</details>

## Simulation Results (Required)

The core accepts the first input at 15 ns. A second start while busy must not restart encryption. The first and second done pulses are due at 115 ns and 225 ns.

![Expected behavior from the reference model](results/simulation.png)

## Simulation Results (Observed)

At 118 ns the complete FIPS ciphertext is visible, `busy=0` and `done=1`. The next block starts at 125 ns.

![Native GTKWave capture of the Icarus simulation](results/gtkwave.png)

### Inspect the traces

Install `gtkwave` and `python3-matplotlib` for the optional visual tools. `make wave` regenerates `build/trace.vcd` and opens the [saved signal layout](results/view.gtkw). `make required` redraws `build/required.png` from the independent expectation. Scripts live in [scripts](scripts/check.py), saved evidence in [results](results/summary.txt) and disposable outputs in `build/`. Use `make clean` to remove only the disposable outputs.

## Limits and next experiment

Educational encryption primitive for a single block. It provides no decryption, authentication, message mode or key management. OpenSSL ECB is used solely as a block test oracle. Functional verification does not establish production security. A next step would add a ready/valid wrapper and test downstream stalls.

## Interview questions

What happens if start remains asserted through completion? Why is the initiation interval eleven clocks? How does the state byte ordering affect ShiftRows?

## References

[FIPS 197](https://doi.org/10.6028/NIST.FIPS.197-upd1) · [SP 800-38A, Appendix F](https://doi.org/10.6028/NIST.SP.800-38A)

[Related design](https://github.com/CircuitSage25/FPGA-Digital-System-Design) · [Engineering portfolio](https://github.com/CircuitSage25/ECE-Engineering-Portfolio) · [MIT license](LICENSE)
