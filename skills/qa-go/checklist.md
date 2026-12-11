# QA checklist — Go
- [ ] Each AC covered by named (sub)tests incl. error cases
- [ ] Handler tests via httptest; integration tests with real deps where the AC needs them
- [ ] Concurrency cases tested; `-race` clean
- [ ] No sleeps for synchronisation; tests independent
- [ ] Failures filed as defects with request/response details
