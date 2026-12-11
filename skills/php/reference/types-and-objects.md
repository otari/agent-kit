# Types and objects

## Value objects / DTOs
```php
final readonly class Money
{
    public function __construct(
        public int $amount,          // minor units (tetri, cents)
        public Currency $currency,   // backed enum
    ) {
        if ($amount < 0) {
            throw new InvalidArgumentException('Amount cannot be negative.');
        }
    }

    public function add(self $other): self
    {
        if ($other->currency !== $this->currency) {
            throw new CurrencyMismatch($this->currency, $other->currency);
        }
        return new self($this->amount + $other->amount, $this->currency);
    }
}
```
- Store money as integers in minor units; never floats.
- `readonly` classes (8.2) make every property readonly.

## Enums
```php
enum BookingStatus: string
{
    case Pending = 'pending';
    case Confirmed = 'confirmed';
    case Cancelled = 'cancelled';

    public function canBeRefunded(): bool
    {
        return $this === self::Cancelled;
    }
}
```
- Put behaviour that depends only on the case on the enum itself.
- `BookingStatus::from($value)` throws on unknown values; `tryFrom` returns null — choose deliberately.

## Interfaces
- Depend on interfaces at boundaries (payment gateways, mailers, external APIs) so they can be faked in tests.
- Keep interfaces small; one reason to change.
