# Testing Go code (developer side)
```go
func TestRequestRefund(t *testing.T) {
    t.Parallel()
    tests := []struct {
        name    string
        amount  int64
        wantErr error
    }{
        {"full refund", 5000, nil},
        {"zero amount", 0, &ValidationError{}},
        {"more than paid", 6000, &ValidationError{}},
    }
    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            t.Parallel()
            svc := NewService(fakeBookings{paid: 5000}, &fakeRefunds{})
            _, err := svc.RequestRefund(context.Background(), 1, tt.amount)
            if tt.wantErr == nil && err != nil {
                t.Fatalf("unexpected error: %v", err)
            }
            var ve *ValidationError
            if tt.wantErr != nil && !errors.As(err, &ve) {
                t.Fatalf("want validation error, got %v", err)
            }
        })
    }
}
```
- Handlers: `httptest.NewRecorder()` + `httptest.NewRequest`; assert status and JSON body.
- Integration tests with a real database behind a build tag or `testing.Short()` check.
- Use `t.Cleanup`, `t.TempDir`, `t.Setenv`; avoid global test state.
