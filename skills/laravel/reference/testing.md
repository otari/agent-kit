# Testing Laravel code (developer side)
```php
it('lets the owner request a refund for a cancelled booking', function () {
    Queue::fake();
    $user = User::factory()->create();
    $booking = Booking::factory()->for($user)->cancelled()->create(['amount' => 5000]);

    $this->actingAs($user)
        ->postJson("/api/bookings/{$booking->id}/refund-requests", ['amount' => 5000, 'reason' => 'Event cancelled'])
        ->assertCreated()
        ->assertJsonPath('data.amount', 5000);

    Queue::assertPushed(SendRefundConfirmation::class);
});

it('forbids refunds on other users bookings', function () {
    $booking = Booking::factory()->cancelled()->create();
    $this->actingAs(User::factory()->create())
        ->postJson("/api/bookings/{$booking->id}/refund-requests", ['amount' => 1, 'reason' => 'x'])
        ->assertForbidden();
});
```
- One behaviour per test; name tests after the behaviour.
- Factories with states (`->cancelled()`) instead of hand-built arrays.
- Unit-test action classes directly; feature-test the HTTP layer.
- Never hit real external services: `Http::fake()` and `Http::preventStrayRequests()`.
