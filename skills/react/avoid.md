# React: avoid → use instead
| Avoid | Use instead |
|---|---|
| Class components in new code | Function components + hooks |
| `useEffect(() => { fetch… setState… }, [])` for server data | TanStack Query/SWR/RTK Query, framework loaders, or Server Components |
| `useEffect` to sync derived state | Compute during render (`const total = items.reduce(...)`) |
| Copying props into state | Use the prop; key the component to reset |
| `forwardRef` in React 19 code | `ref` as a prop |
| `defaultProps` on function components | Default parameter values |
| `propTypes` | TypeScript types |
| Index as `key` in dynamic lists | Stable ids |
| `React.FC` with implicit children | Explicitly typed props (`{ children: ReactNode }` when needed) |
| Create React App | Vite or a framework (Next.js, React Router) |
