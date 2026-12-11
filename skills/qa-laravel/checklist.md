# QA checklist — Laravel
- [ ] Every AC has at least one test named/commented with its id
- [ ] Success, validation (422), unauthenticated (401), forbidden (403), not found (404) covered where applicable
- [ ] Database state and side effects asserted, external calls faked
- [ ] Tests are independent (RefreshDatabase, factories), no sleeps
- [ ] `php artisan test` green on the feature branch; failures filed as defects with repro steps
