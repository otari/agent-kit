# Eloquent in depth

## Eager loading
```php
// Bad: 1 + N queries
$bookings = Booking::latest()->get();
foreach ($bookings as $b) { echo $b->event->title; }

// Good
$bookings = Booking::with(['event:id,title', 'customer:id,name'])
    ->withCount('tickets')
    ->latest()
    ->paginate(20);
```
- Check API Resources: a relation accessed in `toArray()` must be loaded by the query (use `whenLoaded()` to make that explicit).

## Scopes
```php
public function scopeRefundable(Builder $q): void
{
    $q->where('status', BookingStatus::Cancelled)->whereNull('refunded_at');
}
// Booking::refundable()->...
```

## Casts
```php
protected function casts(): array
{
    return [
        'status' => BookingStatus::class,
        'paid_at' => 'immutable_datetime',
        'card_last4' => 'encrypted',
        'meta' => AsArrayObject::class,
    ];
}
```

## Large data
- `chunkById(500, fn ($rows) => ...)` for updates; `lazyById()` for streaming reads; never `->get()` on unbounded tables.
- Use `->select([...])` on wide tables; `->toBase()` when you do not need models.

## Transactions and locking
```php
DB::transaction(function () use ($booking) {
    $booking = Booking::whereKey($booking->id)->lockForUpdate()->firstOrFail();
    // check + update atomically
});
```
- Use `lockForUpdate()` for check-then-write on the same row (e.g. seat availability, refund once).

## Migrations
- Never edit a migration that has run in a shared environment; add a new one.
- For big tables: add columns nullable first, backfill in a job, then add constraints.
