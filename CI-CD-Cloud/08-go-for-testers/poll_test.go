package poll

import (
	"context"
	"errors"
	"net/http"
	"net/http/httptest"
	"sync/atomic"
	"testing"
	"time"
)

func TestUntil(t *testing.T) {
	broken := errors.New("broken")
	tests := []struct {
		name     string
		yesAfter int // 0: never
		failAt   int
		limit    time.Duration
		want     error
	}{
		{"at once", 1, 0, 5 * time.Second, nil},
		{"third try", 3, 0, 5 * time.Second, nil},
		{"check fails", 0, 2, 5 * time.Second, broken},
		{"never", 0, 0, 20 * time.Millisecond, context.DeadlineExceeded},
	}
	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			t.Parallel()
			ctx, cancel := context.WithTimeout(context.Background(), tc.limit)
			defer cancel()
			calls := 0
			err := Until(ctx, time.Millisecond, func() (bool, error) {
				calls++
				if calls == tc.failAt {
					return false, broken
				}
				return calls == tc.yesAfter, nil
			})
			if !errors.Is(err, tc.want) {
				t.Fatalf("got %v, want %v", err, tc.want)
			}
			if tc.yesAfter > 0 && calls != tc.yesAfter {
				t.Errorf("%d calls, want %d", calls, tc.yesAfter)
			}
		})
	}
}

func TestServiceBecomesReady(t *testing.T) {
	var calls atomic.Int32
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		if calls.Add(1) < 3 {
			w.WriteHeader(http.StatusServiceUnavailable)
		}
	}))
	t.Cleanup(server.Close)
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	err := Until(ctx, time.Millisecond, func() (bool, error) {
		r, err := http.Get(server.URL)
		if err != nil {
			return false, err
		}
		defer r.Body.Close()
		return r.StatusCode == http.StatusOK, nil
	})
	if err != nil || calls.Load() != 3 {
		t.Fatalf("err %v after %d calls", err, calls.Load())
	}
}
