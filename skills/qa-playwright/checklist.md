# QA checklist — Playwright
- [ ] Role/label locators; no CSS/XPath unless unavoidable
- [ ] Web-first assertions; zero `waitForTimeout`
- [ ] Independent tests; data set up through the API
- [ ] baseURL from config/env (preview URL in multi-repo)
- [ ] Error paths simulated with `page.route()` where the AC needs them
- [ ] axe scan on key pages; trace on retry
