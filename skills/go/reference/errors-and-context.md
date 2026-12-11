# Errors and context
```go
var ErrBookingNotFound = errors.New("booking not found")

type ValidationError struct{ Field, Reason string }

func (e *ValidationError) Error() string { return e.Field + ": " + e.Reason }

func (s *Service) RequestRefund(ctx context.Context, bookingID int64, amount int64) (*Refund, error) {
    b, err := s.bookings.Get(ctx, bookingID)
    if err != nil {
        return nil, fmt.Errorf("get booking %d: %w", bookingID, err)
    }
    if amount <= 0 || amount > b.Paid {
        return nil, &ValidationError{Field: "amount", Reason: "must be between 1 and the paid amount"}
    }
    return s.refunds.Create(ctx, b.ID, amount)
}

// handler maps errors to HTTP once, at the edge
switch {
case errors.Is(err, ErrBookingNotFound):
    writeError(w, http.StatusNotFound, "booking_not_found")
case errors.As(err, &vErr):
    writeError(w, http.StatusUnprocessableEntity, vErr.Field)
default:
    slog.ErrorContext(ctx, "request refund", "err", err)
    writeError(w, http.StatusInternalServerError, "internal")
}
```
- Timeouts at the edge: `ctx, cancel := context.WithTimeout(ctx, 3*time.Second); defer cancel()`.
- Database: `QueryContext`, `ExecContext`; always `rows.Close()` and check `rows.Err()`.
