# API endpoints in Laravel

## Shape of a write endpoint
```php
// routes/api.php
Route::post('bookings/{booking}/refund-requests', StoreRefundRequestController::class)
    ->middleware('auth:sanctum');

// app/Http/Controllers/StoreRefundRequestController.php
final class StoreRefundRequestController
{
    public function __invoke(StoreRefundRequest $request, Booking $booking, RequestRefund $action): RefundRequestResource
    {
        Gate::authorize('requestRefund', $booking);
        $refund = $action->handle($booking, $request->validated());
        return RefundRequestResource::make($refund);  // 201 via ->response()->setStatusCode(201) if needed
    }
}
```

## Form Request
```php
final class StoreRefundRequest extends FormRequest
{
    public function rules(): array
    {
        return [
            'amount' => ['required', 'integer', 'min:1'],
            'reason' => ['required', 'string', 'max:500'],
        ];
    }
}
```
- `authorize()` may return true when the policy is checked in the controller; do not leave both empty.

## Resources
- Expose only what the client needs; never `parent::toArray()` blindly.
- Dates as ISO 8601 strings; money as integer minor units plus currency.
- Use `whenLoaded()` / `whenCounted()` for optional relations.

## Errors
- Validation errors: Laravel's default 422 JSON shape — keep it consistent across the API.
- Domain errors: throw a specific exception and render it in `bootstrap/app.php` → `withExceptions()` with a stable error code.

## Contract
- When the project has an OpenAPI contract, the endpoint, request and response must match it exactly; update the contract in the same change.
