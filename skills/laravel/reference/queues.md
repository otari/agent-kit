# Queues and jobs
```php
final class SendRefundConfirmation implements ShouldQueue, ShouldBeUnique
{
    use Queueable;

    public int $tries = 5;
    public array $backoff = [10, 60, 300];
    public int $timeout = 30;

    public function __construct(public RefundRequest $refund) {}

    public function uniqueId(): string { return (string) $this->refund->id; }

    public function handle(Mailer $mailer): void
    {
        if ($this->refund->confirmation_sent_at) {
            return; // idempotent: already done
        }
        $mailer->to($this->refund->customer)->send(new RefundConfirmed($this->refund));
        $this->refund->forceFill(['confirmation_sent_at' => now()])->save();
    }

    public function failed(Throwable $e): void
    {
        report($e);
    }
}

// dispatch only after the transaction commits
SendRefundConfirmation::dispatch($refund)->afterCommit();
```
- External API calls inside jobs: set HTTP timeouts and retries (`Http::timeout(10)->retry(3, 200)`).
- Long batches: `Bus::batch()` with progress tracking; never one giant job.
