---
title: Go for test engineers
priority: 3
jd: Go, Automation framework design
---
## Keywords to say
compiled to one file · goroutine: light, channel: hand over · `context` for time limits and stopping · errors are values, `%w`, `errors.Is` · interface fulfilled without declaring it · `defer` · slice shares memory · **table-driven tests**, `t.Run`, `t.Parallel` · `httptest` · `go test -race`, `-cover`, `-bench`, fuzzing

## 30-second answer
Go is the language of Docker, Kubernetes, Terraform and k6, and that is why it appears in job descriptions for platform and performance testing. It is small: structs, interfaces, functions, no inheritance, no exceptions. **Errors are return values** that I check at once. Concurrency is built in: a **goroutine** costs a few kilobytes, and **channels** hand over data. Testing belongs to the language: `go test` needs no framework. The usual style is the **table-driven test**, one list with cases and one loop. With `-race` it finds data races, and so I would turn it on in every pipeline.

## Learn
### Types, interfaces, errors
{{code: basics.go#basics}}

### Workers with channels
The same task as in every concurrency round: run n tests, at most k at a time.

{{code: basics.go#workers}}

### Traps that are asked
{{code: basics.go#traps}}

### Testing: code and table-driven test
{{code: poll.go}}

{{code: poll_test.go}}

```bash
go test ./...                       # everything
go test -run 'TestUntil/never' -v   # one case
go test -race -count=20 ./...       # find races and flaky tests
go test -cover ./...
go test -bench=. -benchmem          # time and allocations per operation
go test -fuzz=FuzzParse             # random input, keeps the failing one
```

## Interview questions
### What is a goroutine? How does it differ from a thread?
A function that runs concurrently, managed by the Go runtime. Starts with a stack of about 2 KB that grows. Many thousands share a few operating system threads.

### Channel: buffered or unbuffered?
Unbuffered: sender waits until the receiver takes it. Buffered: waits only if it is full. Rule: the **sender** closes, never the receiver.

### What does `select` do?
Waits for several channels at once and takes the first that is ready. Typical: result or `ctx.Done()`.

### What is `context` for?
Passes time limits and cancellation through all calls. First parameter, and never stored in a struct.

### How does Go handle errors?
As the last return value. Wrap with `%w`, compare with `errors.Is` and `errors.As`. `panic` only for errors of the programmer.

### How does an interface work in Go?
A type fulfils it when it has the methods. The user of the interface defines it, small, often with one method. This makes fakes in tests very easy.

### Slice or array?
Array: fixed length, copied when passed. Slice: pointer, length, capacity. Several slices can point to the same memory, see the trap above.

### What does `defer` do?
Runs at the end of the function, in reverse order. Good for `Close` and `Unlock`. Arguments are calculated at once.

### How do you find a race?
`go test -race`. It finds only races that really happen in the run, so use many repetitions and realistic concurrency.

### What is a goroutine leak? How do you test for it?
A goroutine waits forever, for example at a channel nobody reads. Compare `runtime.NumGoroutine()` before and after, or use the library `goleak`.

### Which test tools does Go have?
In the language: `testing`, `httptest`, benchmarks, fuzzing, coverage. Outside: `testify` for asserts and mocks, `testcontainers-go`, `ginkgo` for BDD.

### Why does k6 use Go but the scripts are JavaScript?
Go runs thousands of virtual users as goroutines on one machine. JavaScript is easier for the author of the test. Each virtual user has its own JavaScript runtime, and that costs memory.

### Python or Go for a test tool?
Python: quick to write, large libraries, good for tests of web and data. Go: one file without installation, high concurrency, good for command line tools and load generators.

## Traps
- Ignoring an error with `_`.
- Writing to a map from several goroutines: the program stops.
- Until Go 1.21 the loop variable was shared by all closures. Since 1.22 each round has its own.

## Lead angle
Be honest about your level: "I read Go and write small tools, my main language is Python." Then show you know the point: tests in the same language as the service are maintained by the developers too.
