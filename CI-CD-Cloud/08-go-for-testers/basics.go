package main

import (
	"context"
	"errors"
	"fmt"
	"slices"
	"sync"
	"sync/atomic"
)

func must(ok bool, what string) {
	if !ok {
		panic(what)
	}
}

// @@ basics

type Result struct {
	Name   string
	Millis int
}

// Reporter is fulfilled by every type that has this method. Nothing has to be declared.
type Reporter interface {
	Report(r Result) error
}

type Memory struct{ Lines []string } // a fake for tests

var ErrNoName = errors.New("result without a name")

func (m *Memory) Report(r Result) error { // pointer receiver: may change m
	if r.Name == "" {
		return ErrNoName
	}
	m.Lines = append(m.Lines, fmt.Sprintf("%s %dms", r.Name, r.Millis))
	return nil
}

func reportAll(to Reporter, results []Result) error {
	for i, r := range results {
		if err := to.Report(r); err != nil {
			return fmt.Errorf("result %d: %w", i, err) // %w keeps the cause
		}
	}
	return nil
}

// @@ end

// @@ workers

func runAll(ctx context.Context, names []string, workers int,
	run func(context.Context, string) Result) []Result {
	jobs := make(chan int)
	results := make([]Result, len(names))
	var wg sync.WaitGroup
	for range workers {
		wg.Add(1) // since Go 1.25 shorter: wg.Go(func() { ... })
		go func() {
			defer wg.Done()
			for i := range jobs { // ends when jobs is closed
				results[i] = run(ctx, names[i]) // own element: no race
			}
		}()
	}
	for i := range names {
		jobs <- i // waits until a worker is free
	}
	close(jobs)
	wg.Wait()
	return results
}

// @@ end

type myError struct{}

func (*myError) Error() string { return "mine" }

func noError() error {
	var e *myError
	return e // a nil pointer inside a non-nil interface
}

func order() (s string) {
	defer func() { s += "3" }()
	defer func() { s += "2" }()
	return "1"
}

func main() {
	m := &Memory{}
	must(reportAll(m, []Result{{"login", 120}, {"pay", 300}}) == nil, "no error expected")
	must(slices.Equal(m.Lines, []string{"login 120ms", "pay 300ms"}), "lines")
	err := reportAll(m, []Result{{"a", 1}, {}})
	must(errors.Is(err, ErrNoName) && err.Error() == "result 1: result without a name", "wrapped")

	var now, most atomic.Int32
	names := make([]string, 50)
	for i := range names {
		names[i] = fmt.Sprint("test", i)
	}
	got := runAll(context.Background(), names, 4, func(_ context.Context, n string) Result {
		if v := now.Add(1); v > most.Load() {
			most.Store(v)
		}
		defer now.Add(-1)
		return Result{n, len(n)}
	})
	must(len(got) == 50 && got[49].Name == "test49" && most.Load() <= 4, "pool")

	// @@ traps
	a := []int{1, 2, 3, 4}
	b := append(a[:2], 99) // there is room left, so it writes into a
	must(a[2] == 99 && b[2] == 99, "a and b share memory")
	c := append(a[:2:2], 7) // capacity limited to 2: own memory
	must(a[2] == 99 && c[2] == 7, "separate")

	var empty map[string]int // reading a nil map is fine, writing would panic
	must(empty["x"] == 0, "zero value")

	results := []Result{{"a", 1}}
	for _, r := range results {
		r.Millis = 500 // changes only a copy
		must(r.Millis == 500, "copy")
	}
	must(results[0].Millis == 1, "original unchanged")

	must(noError() != nil, "an interface that holds a nil pointer is not nil")
	must(order() == "123", "defer runs backwards")
	// @@ end
	fmt.Println("ok")
}
