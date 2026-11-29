# CSC4303 Assignment-5: JSON RPC Library (100 points + 20 bonus points)

### Deadline: November 29, 2026, 23:59 (UTC+8)

### Name:

### Student ID:

## Overview

In this assignment, you will implement a minimal Remote Procedure Call (RPC) library. A Python client calls functions on a C server. Messages are JSON, carried over a TCP connection and framed with a 4-byte length prefix.

The work is the client stub, the server stub, the socket send/receive path, and the JSON wrappers that register the provided C functions. The goal is to understand stubs, dispatch, network framing, and error handling.

## Protocol

Each message on the TCP connection is a 4-byte length prefix in network byte order (big-endian), followed by a JSON payload of that many bytes.

* Request: `{"function": "<name>", "args": [arg1, arg2, ...]}`
* Success: `{"status": "success", "result": <value>}`
* Error: `{"status": "error", "message": "<error_string>"}`

The server uses the bundled cJSON library. Read its documentation before you start: https://github.com/DaveGamble/cJSON

The client maps a missing function to `FunctionNotFoundError`, an argument or execution failure to `ExecutionError`, a broken or closed socket to `ConnectionError`, a JSON encoding failure to `MarshalingError`, and a response that does not follow the status format above to `ProtocolError`.

Use only the C standard library, the POSIX socket API, cJSON, and the Python standard library. The provided Makefile already links `pthread`. Introducing any other library or package receives 0 on this assignment.

A memory leak or buffer overflow reduces the mark of the affected component. On the server, a wrapper that cannot execute the call returns a NULL pointer so the stub can send an error response.

The Python client is the smaller piece. Implementing it first makes the server error paths easier to see.

## Required Experimental Environment

**Complete and run this assignment on one `t3.small` Amazon EC2 instance in your course's AWS Academy Learner Lab.** Running the assignment on a personal computer, a local virtual machine, or a different instance type is not a supported course environment. All grading runs will use the environment below.

| Item | Required Configuration |
|------|------------------------|
| Platform | AWS Academy Learner Lab |
| EC2 instance | One `t3.small` instance (2 vCPUs, 2 GiB RAM) |
| Operating system | Ubuntu Server 24.04 LTS, 64-bit x86 (AMD64) |
| C toolchain | `gcc` and `make` from `build-essential`; C17 (`-std=c17`) |
| Python | System Python 3.12; Python standard library |
| Processes | The C server and the Python client on this single instance |
| Communication | TCP over `127.0.0.1`, port `5001` |

No deployment across multiple EC2 instances is required. The RPC port does not need an inbound security-group rule, because the client connects through the loopback interface.

### Setup and Execution

1. Start your Learner Lab session and open its AWS console. Launch one `t3.small` instance with Ubuntu Server 24.04 LTS (x86-64) in a Region permitted by your course's Learner Lab. The default root volume is sufficient; retain at least the AMI's required minimum. Connect to the instance terminal. If the required instance type is unavailable in your lab, contact the teaching staff.
2. Install or check the tools on the instance:

   ```bash
   sudo apt update
   sudo apt install -y build-essential python3 unzip zip
   gcc --version
   make --version
   python3 --version
   ```

3. Upload and extract the starter package on the instance. Complete the TODOs listed below, then build and run the server:

   ```bash
   cd Assignment-5/server_app
   make
   ./server 5001
   ```

   Leave this server running. In a second terminal on the same instance:

   ```bash
   cd Assignment-5
   python3 client_app/main.py 127.0.0.1 5001
   python3 client_app/test.py 127.0.0.1 5001
   python3 client_app/benchmark.py 127.0.0.1 5001
   ```

   Run one client program at a time and wait for it to finish before starting another. Grading uses `127.0.0.1` and port `5001`.

4. Port `5001` does not need an inbound security-group rule. Configure access for your terminal connection method; for direct SSH, allow TCP port 22 from your own IP address.
5. Package and download your code using the submission instructions below. Stop the instance when you finish working and follow your Learner Lab's session instructions.

## Project Structure

```
.
├── README.md                              # This file
├── rpc_lib/
│   ├── c/
│   │   ├── include/
│   │   │   ├── cJSON.h                    # Provided JSON library
│   │   │   ├── rpc_connection.h           # Socket and length-prefix API
│   │   │   └── rpc_server_stub.h          # Server stub API
│   │   └── src/
│   │       ├── cJSON.c                    # Provided JSON library
│   │       ├── rpc_connection.c           # YOUR WORK: framed socket I/O
│   │       └── rpc_server_stub.c          # YOUR WORK: dispatch and accept loop
│   └── python/
│       ├── rpc_client_stub.py             # YOUR WORK: Python client stub
│       └── rpc_exceptions.py              # Provided exception types
├── server_app/
│   ├── Makefile                           # Provided build
│   ├── main.c                             # YOUR WORK: JSON wrappers and registration
│   ├── functions.h                        # Provided function declarations
│   └── functions.c                        # Provided function implementations
└── client_app/
    ├── main.py                            # Provided demo client
    ├── test.py                            # Provided tests (do not modify)
    └── benchmark.py                       # Provided benchmark (do not modify)
```

Complete the TODOs in these four files only:

* `rpc_lib/c/src/rpc_connection.c`
* `rpc_lib/c/src/rpc_server_stub.c`
* `rpc_lib/python/rpc_client_stub.py`
* `server_app/main.c`

Leave the headers, cJSON, `functions.c`, `functions.h`, `Makefile`, exception classes, and the three Python programs in `client_app/` unchanged. Teaching staff may restore those provided files from the starter before running your submission.

## Assignment Requirements

### Part 1: C Connection Handling

In `rpc_connection.c`, implement:

1. **`connection_receive_data`** — Receive exactly the requested number of bytes, retrying partial reads. Return a `malloc`'d buffer, or NULL on failure.
2. **`connection_receive_length_prefix`** — Receive 4 bytes and convert them with `ntohl`. Return a `malloc`'d `uint32_t`, or NULL on failure.
3. **`connection_send_data`** — Send every byte, retrying partial writes and `EINTR`. Return false when the connection is closed or a send fails.

### Part 2: C Server Stub

In `rpc_server_stub.c`, implement:

4. **`rpc_server_register_function`** — Register a handler before the server is running. Reject registration while running or when the registry is full.
5. **`process_json_request`** — Parse a request, check `function` and `args`, look up the handler, call it, and return a `malloc`'d buffer containing the 4-byte length prefix followed by the JSON response.
6. **`handle_client`** — Read framed requests and write framed responses until the connection closes.
7. **`rpc_server_start`** — Listen with the provided `setup_listening_socket`, accept clients, and handle one connection at a time.

`rpc_server_create`, `rpc_server_destroy`, and `setup_listening_socket` are provided.

### Part 3: Python Client Stub

In `rpc_client_stub.py`, implement:

8. **`connect`** and **`disconnect`** — Open and close the TCP socket, and keep `self._is_connected` accurate.
9. **`_send_all`** and **`_recv_all`** — Send and receive an exact byte sequence.
10. **`_handle_socket_error`** — Close the socket and raise `ConnectionError`.
11. **`call`** — Send `{"function", "args"}` with a 4-byte length prefix, read the framed response, and return the result or raise the exception that matches the server status.

The context-manager methods are provided. They call `connect` and `disconnect`.

### Part 4: Server Application

In `server_app/main.c`, implement the nine wrappers and keep the registrations in `main`. The comments on `handle_add` are the pattern for the other wrappers. `functions.c` already implements the C functions. `echo` has no separate implementation: return its single argument unchanged.

| Wrapper | Remote behavior |
|---------|-----------------|
| `handle_add` | Two integers; return their sum |
| `handle_greet` | One string; return `Hello, <name>!` |
| `handle_is_positive` | One number; return a JSON boolean |
| `handle_echo` | One JSON value; return that value |
| `handle_no_return` | No arguments; return JSON null |
| `handle_divide` | Two integers; division by zero is an execution error |
| `handle_sum_array` | One array of integers; return the sum |
| `handle_process_person` | One object with `name`, `age`, and `is_student` |
| `handle_get_greetings` | One array of strings; return an array of greetings |

Return NULL when the arguments are missing, have the wrong shape, or the call cannot be executed.

## Testing

`client_app/test.py` and `client_app/main.py` are provided. **Do not modify them.** Start `./server 5001` first, then run:

```bash
python3 client_app/test.py 127.0.0.1 5001
```

| Test function | What it exercises |
|---------------|-------------------|
| `test_basic_functionality` | `add`, `greet`, `is_positive`, `no_return` |
| `test_argument_validation` | Too many arguments, too few arguments, wrong types |
| `test_error_handling` | Unknown function, invalid arguments, division by zero |
| `test_reconnection` | A call after `disconnect`, then another call after `connect` |
| `test_complex_data` | `sum_array`, `process_person`, `get_greetings` |

`main.py` additionally calls `echo` and prints the same families of results. For `add`, a float argument may be rejected with `ExecutionError` or accepted if your wrapper converts it. Both outcomes pass `test_argument_validation`.

The tests print check marks and also catch some failures without stopping. A completion line or a zero exit status does not by itself establish correctness. Read the lines for each case. An assertion failure in the basic or complex tests stops that run.

`benchmark.py` is provided with the tests. Do not modify it. It prints three sections: call cost for different arguments, echo cost from 10 bytes to 1 MB, and a one-second throughput run for `add` and a 1 KB `echo`. Each row reports the median time per call, in microseconds, and the call rate. Returned values are checked during the run. A full run takes roughly ten seconds. These timings are not part of the base mark.

## Bonus: Performance Optimization (20 points)

The bonus is a second implementation. Copy your completed tree to `Assignment-5/bonus/` and optimize only that copy. Leave the required implementation outside `bonus/` unchanged.

You can change the encoding, remove extra copies, or shorten the send and receive path. Run `benchmark.py` on the required server and again on the bonus server, and compare the one-second throughput lines and the payload rows from 10 KB up. Keep the change when that difference is clear. The bonus copy must still build with `gcc -std=c17` and Python 3.12, must use no additional libraries, and must pass the same `test.py` against `127.0.0.1:5001`. Keep the same commands, relative to the `bonus/` directory:

```bash
cd Assignment-5/bonus/server_app
make
./server 5001
```

```bash
cd Assignment-5/bonus
python3 client_app/test.py 127.0.0.1 5001
python3 client_app/benchmark.py 127.0.0.1 5001
```

If you change the wire format, update the client inside `bonus/` so these two commands still pass. There is no written report. The teaching staff will build this tree and measure it on the grading instance.

## Submission Guidelines

1. Complete the required TODOs and test the server and client in the required Learner Lab `t3.small` environment.
2. Submit **code only** in one ZIP file. Include your four completed source files and the original provided sources needed to build and run them. Keep these file names and the following directory structure:

   ```text
   <Your_ID>_hw5.zip
   └── Assignment-5/
       ├── client_app/
       │   ├── benchmark.py
       │   ├── main.py
       │   └── test.py
       ├── rpc_lib/
       │   ├── c/include/
       │   ├── c/src/
       │   └── python/
       └── server_app/
           ├── functions.c
           ├── functions.h
           ├── main.c
           └── Makefile
   ```

   If you attempt the bonus, also include `Assignment-5/bonus/` with that same internal layout. Do not include `README.md`, `report.md`, benchmark output, screenshots, `__pycache__`, object files, the `server` binary, virtual environments, SSH keys, or additional test files. No report, saved results, or screenshots are required.

3. Name the ZIP file **`<Your_ID>_hw5.zip`**, replacing `<Your_ID>` with your student ID, and upload it to **Blackboard**. For example, student ID `123456789` must submit `123456789_hw5.zip`. Do not rename the source files or add an extra parent directory.

   From the parent directory of `Assignment-5`, replace `123456789` with your own student ID. Remove any previous ZIP of the same name first, then create a fresh archive:

   ```bash
   rm -f 123456789_hw5.zip
   make -C Assignment-5/server_app clean
   zip 123456789_hw5.zip \
     Assignment-5/client_app/benchmark.py \
     Assignment-5/client_app/main.py \
     Assignment-5/client_app/test.py \
     Assignment-5/rpc_lib/c/include/cJSON.h \
     Assignment-5/rpc_lib/c/include/rpc_connection.h \
     Assignment-5/rpc_lib/c/include/rpc_server_stub.h \
     Assignment-5/rpc_lib/c/src/cJSON.c \
     Assignment-5/rpc_lib/c/src/rpc_connection.c \
     Assignment-5/rpc_lib/c/src/rpc_server_stub.c \
     Assignment-5/rpc_lib/python/rpc_client_stub.py \
     Assignment-5/rpc_lib/python/rpc_exceptions.py \
     Assignment-5/server_app/Makefile \
     Assignment-5/server_app/functions.c \
     Assignment-5/server_app/functions.h \
     Assignment-5/server_app/main.c
   unzip -l 123456789_hw5.zip
   ```

   Updating an existing ZIP can retain old files. The required archive contains the 15 source files listed above. For the bonus, clean `Assignment-5/bonus/server_app` and add that directory's source files as well. The archive must not contain `README.md` or a report.

4. **Late Submission Policy:** Each student’s first late assignment across the entire course receives **80% of the mark earned (mark × 0.8)**, and all subsequent late assignments receive **0 marks**.

## Grading Criteria

**The final mark is determined by the behavior of the submitted code when the teaching staff run it on a single AWS Academy Learner Lab `t3.small` EC2 instance, with the C server and Python client on that instance, using Ubuntu 24.04 LTS, gcc C17, and Python 3.12.** Student-provided logs, reports, screenshots, or results from another environment are not grading evidence.

The required programming tasks remain those of the original Assignment 5. The written-report component is removed. The assignment uses a **100-point base scale**, with **20 optional bonus points** for a separate, faster implementation. The four base weights follow the original implementation weights of 2, 3, 3, and 1.

| Component | Base Weight | Points | Runtime Criteria |
|-----------|-------------|--------|------------------|
| **C Connection Handling** | 22% | 22 | Framed sends and receives handle partial I/O and failed connections. The 4-byte prefix is network byte order. |
| **C Server Stub** | 33% | 33 | Registration, lookup, JSON parsing, success and error responses, and the accept loop behave as specified. |
| **Python Client Stub** | 34% | 34 | `call` sends a framed JSON request, returns the result, and raises the exception class that matches the failure. Reconnect after `disconnect` works. |
| **Server Application** | 11% | 11 | All nine registered functions return the specified results. Bad arguments and division by zero become execution errors. |
| **Performance Optimization (Bonus)** | — | +20 | The separate `bonus/` tree passes `test.py`. On the grading instance, the throughput lines and the payload rows from 10 KB up in `benchmark.py` are clearly faster than the required implementation. |

Teaching staff will run the original `test.py` and `main.py` against the submitted server, and will inspect the returned values and exception types rather than relying only on printed success lines. The provided client programs, cJSON sources, headers, Makefile, and `functions.c` must remain unmodified. Do not hard-code example outputs or test-specific results. There is no separate report score. Benchmark timings affect only the bonus, and only the timings measured by the teaching staff count.

The base components total **100 points**. The optional optimization adds up to **20 points**, so the maximum score for this assignment is **120 points before any late-submission penalty**.

Good luck, and enjoy implementing your RPC library!
