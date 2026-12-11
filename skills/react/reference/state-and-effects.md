# State and effects
```tsx
// Derived value: no state, no effect
function Cart({ items }: { items: Item[] }) {
  const total = items.reduce((sum, i) => sum + i.price * i.qty, 0);
  return <p>{formatMoney(total)}</p>;
}

// Server data with TanStack Query
function RefundStatus({ id }: { id: number }) {
  const { data, isPending, error } = useQuery({
    queryKey: ["refund", id],
    queryFn: ({ signal }) => fetchRefund(id, signal),
  });
  if (isPending) return <Spinner />;
  if (error) return <ErrorMessage error={error} />;
  return <StatusBadge status={data.status} />;
}

// A real external system: effect with cleanup
function useOnlineStatus() {
  const [online, setOnline] = useState(() => navigator.onLine);
  useEffect(() => {
    const on = () => setOnline(true), off = () => setOnline(false);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => { window.removeEventListener("online", on); window.removeEventListener("offline", off); };
  }, []);
  return online;
}
```
- Reset a component's state when an id changes with `key={id}` instead of an effect.
