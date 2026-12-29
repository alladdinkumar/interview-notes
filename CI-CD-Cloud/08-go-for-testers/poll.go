// Package poll waits for a condition instead of sleeping.
package poll

import (
	"context"
	"fmt"
	"time"
)

// Until repeats check until it says yes, fails, or the context ends.
func Until(ctx context.Context, pause time.Duration, check func() (bool, error)) error {
	for {
		ok, err := check()
		if err != nil {
			return fmt.Errorf("check failed: %w", err)
		}
		if ok {
			return nil
		}
		select {
		case <-ctx.Done():
			return ctx.Err()
		case <-time.After(pause):
		}
	}
}
