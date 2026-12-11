# Signals and control flow
```ts
@Component({
  selector: "app-refund-form",
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="submit()">
      <label for="amount">Amount</label>
      <input id="amount" type="number" formControlName="amount" />
      @if (form.controls.amount.invalid && form.controls.amount.touched) {
        <p role="alert">Amount must be between 1 and {{ maxAmount() }}</p>
      }
      <button type="submit" [disabled]="form.invalid || pending()">Request refund</button>
    </form>
  `,
})
export class RefundFormComponent {
  private refunds = inject(RefundService);
  private fb = inject(FormBuilder).nonNullable;

  bookingId = input.required<number>();
  maxAmount = input.required<number>();
  submitted = output<number>();

  pending = signal(false);
  form = this.fb.group({
    amount: [0, [Validators.required, Validators.min(1)]],
    reason: ["", [Validators.required, Validators.maxLength(500)]],
  });

  submit() {
    if (this.form.invalid) return;
    this.pending.set(true);
    this.refunds.request(this.bookingId(), this.form.getRawValue())
      .pipe(finalize(() => this.pending.set(false)))
      .subscribe((id) => this.submitted.emit(id));   // completes after one value
  }
}
```
```html
@for (event of events(); track event.id) {
  <app-event-card [event]="event" />
} @empty {
  <p>No events found.</p>
}
@defer (on viewport) { <app-seat-map /> } @placeholder { <p>Loading seat map…</p> }
```
