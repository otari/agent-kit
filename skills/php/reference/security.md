# PHP security details
- **SQL:** bound parameters only. Dynamic column/table names come from an allow-list, never from input.
- **Output:** HTML-escape with `htmlspecialchars($v, ENT_QUOTES, 'UTF-8')` or the template engine's auto-escaping; JSON via `json_encode` with `JSON_THROW_ON_ERROR`.
- **Files:** never use user input in file paths without normalising and checking against an allowed base directory; validate MIME type and size of uploads; store uploads outside the web root.
- **Randomness:** `random_bytes()` / `random_int()` for tokens; never `rand()`/`mt_rand()` for security.
- **Comparison:** `hash_equals()` for comparing secrets/tokens.
- **Deserialisation:** JSON, not `unserialize`; if you must, pass `['allowed_classes' => false]`.
- **Dependencies:** run `composer audit`; do not add abandoned packages.
