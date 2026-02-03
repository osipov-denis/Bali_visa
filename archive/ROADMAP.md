# Product Roadmap

**Project:** Bali Visa Auto-Extension Application
**Vision:** Fully automated visa monitoring and renewal system
**Last Updated:** 2026-02-01

---

## Overview

```
Phase 1 (MVP)    Phase 2           Phase 3          Phase 4
Jan-Feb 2026     Mar-Apr 2026      May-Jun 2026     Q3-Q4 2026
    │                │                 │                │
    ├─ Manual       ├─ Form Auto     ├─ Scheduled     ├─ Multi-user
    ├─ Check        ├─ Doc Upload    ├─ Telegram      ├─ Dashboard
    └─ Navigate     └─ Payment       └─ Email         └─ Cloud
```

---

## 2026 Q1: MVP Foundation (Jan-Feb)

**Goal:** Validate core workflow - login, check status, navigate to extension page

### Week 1-2: Core Infrastructure ✅ IN PROGRESS
**Status:** 🚧 In Progress
**Target Completion:** 2026-02-08

- [x] Project setup and repository initialization
- [x] PRD creation and approval
- [x] Architecture documentation (ARCHITECTURE.md)
- [x] Testing strategy (TESTING.md)
- [x] Decision log setup (DECISIONS.md)
- [ ] Environment setup automation
- [ ] Dependency installation script
- [ ] Configuration templates (.env.example)

**Deliverables:**
- Repository with full documentation
- Development environment ready
- Team onboarded

---

### Week 3-4: Authentication & Visa Checking
**Status:** ⏳ Planned
**Target Completion:** 2026-02-22

**Authentication (Phase 1.3-1.4):**
- [ ] Playwright browser initialization
- [ ] Login page navigation
- [ ] Credential input automation
- [ ] reCAPTCHA detection
- [ ] Manual CAPTCHA solving workflow
- [ ] Session management

**Visa Status Checking (Phase 1.5-1.7):**
- [ ] Navigate to stay-permit page
- [ ] Parse visa table HTML
- [ ] Extract visa records (arrival_date, expired_date, status)
- [ ] Sort and select latest visa
- [ ] Calculate days until expiry
- [ ] Implement notification threshold logic (15 days)

**Testing:**
- [ ] Unit tests for parsing logic
- [ ] Integration test for full login flow
- [ ] Manual testing with test account

**Deliverables:**
- Working login automation
- Visa status checking
- Console output with visa details

---

### Week 5-6: Extension Flow & MVP Completion
**Status:** ⏳ Planned
**Target Completion:** 2026-03-08

**Extension Navigation (Phase 1.8-1.9):**
- [ ] Validate extension eligibility (status = "TERBIT")
- [ ] Check for "EXTEND" option in Action dropdown
- [ ] Click EXTEND link
- [ ] Navigate to product-selection page
- [ ] Verify URL pattern
- [ ] Take screenshot for verification
- [ ] **STOP HERE** (MVP boundary)

**Integration & Polish (Phase 1.10):**
- [ ] Orchestrate all modules in main.py
- [ ] Comprehensive error handling
- [ ] Logging at all steps
- [ ] User-friendly console messages
- [ ] README.md with usage instructions

**Testing & Validation:**
- [ ] End-to-end manual testing
- [ ] Test with multiple visa scenarios
- [ ] Error scenario testing (invalid credentials, no visa, etc.)
- [ ] Code coverage > 80%

**Deliverables:**
- ✅ **MVP Complete:** Login → Check → Navigate to Extension
- 📸 Screenshot of product-selection page
- 📚 Usage documentation
- ✅ All Phase 1 tests passing

---

## 2026 Q2: Automation (Mar-Apr)

**Goal:** Automate the extension form filling and submission process

### Month 1: Form Automation (March)
**Status:** ⏳ Planned
**Target Completion:** 2026-03-31

#### Week 1-2: Product Selection & Form Navigation

- [ ] Parse available products on product-selection page
- [ ] Select appropriate product (e.g., "B211A Extension")
- [ ] Click "Next" / "Continue" button
- [ ] Navigate to form page
- [ ] Identify all form fields

**Research Tasks:**
- [ ] Document all form fields (name, type, required/optional)
- [ ] Identify field validation rules
- [ ] Test manual form submission flow

**Deliverables:**
- Form field mapping document
- Navigation logic to form page

---

#### Week 3-4: Form Filling Automation

- [ ] Personal information auto-fill (from config)
- [ ] Address auto-fill
- [ ] Passport details auto-fill
- [ ] Date picker handling
- [ ] Dropdown selection automation
- [ ] Checkbox handling

**Data Management:**
- [ ] Extend config.yaml with personal details
- [ ] Secure storage of sensitive data
- [ ] Validation before submission

**Testing:**
- [ ] Test auto-fill accuracy
- [ ] Validate all required fields filled
- [ ] Test form validation error handling

**Deliverables:**
- Auto-fill functionality for all form fields
- Config template with all required data

---

### Month 2: Document Upload & Payment (April)
**Status:** ⏳ Planned
**Target Completion:** 2026-04-30

#### Week 1-2: Document Upload

- [ ] File upload input detection
- [ ] Upload passport scan
- [ ] Upload passport photo
- [ ] Upload additional documents (if required)
- [ ] Verify successful upload (preview image)
- [ ] Handle upload errors

**File Management:**
- [ ] Define document folder structure
- [ ] Validate file format (JPEG, PDF)
- [ ] Validate file size limits
- [ ] Compress images if needed

**Testing:**
- [ ] Test various file formats
- [ ] Test file size edge cases
- [ ] Test upload failure scenarios

**Deliverables:**
- Document upload automation
- File validation logic
- Upload error handling

---

#### Week 3-4: Payment Flow

- [ ] Navigate to payment page
- [ ] Extract payment amount
- [ ] Extract payment deadline
- [ ] Display payment instructions to user
- [ ] **Manual payment** (not automated - security/legal)
- [ ] Detect payment completion (polling status page)
- [ ] Confirm extension submission

**Notification:**
- [ ] Alert user when payment required
- [ ] Include amount and deadline in notification
- [ ] Provide payment link

**Verification:**
- [ ] Check application status after payment
- [ ] Verify new visa record appears in table
- [ ] Log successful extension

**Deliverables:**
- Payment detection and notification
- Payment verification logic
- End-to-end extension flow (except manual payment)

---

## 2026 Q3: Monitoring & Alerts (May-Jun)

**Goal:** Scheduled automated checks and proactive notifications

### Month 1: Scheduled Checks (May)
**Status:** ⏳ Planned
**Target Completion:** 2026-05-31

#### Scheduler Implementation

- [ ] Install APScheduler
- [ ] Configure cron schedule (daily checks)
- [ ] Implement job scheduling
- [ ] Error recovery mechanism
- [ ] Job logging and monitoring

**Configuration:**
```yaml
schedule:
  check_interval: "0 9 * * *"  # Every day at 9 AM
  timezone: "Asia/Jakarta"
```

**Automation Improvements:**
- [ ] Headless browser mode (no GUI)
- [ ] Session persistence (avoid CAPTCHA on every run)
- [ ] Retry logic for transient failures

**Monitoring:**
- [ ] Log all automated runs
- [ ] Alert on consecutive failures
- [ ] Health check endpoint

**Deliverables:**
- Daily automated visa checks
- Error recovery mechanism
- Automated run logs

---

### Month 2: Notification System (June)
**Status:** ⏳ Planned
**Target Completion:** 2026-06-30

#### Week 1-2: Telegram Notifications

- [ ] Create Telegram bot (@BotFather)
- [ ] Implement python-telegram-bot integration
- [ ] Format notification messages
- [ ] Send on visa expiry warning
- [ ] Send on extension completion
- [ ] Send on errors

**Notification Examples:**

```
🚨 Visa Expiration Alert

Your Indonesia visa expires in 10 days!
📅 Expiry Date: 2026-06-15

Please extend your visa as soon as possible.

🔗 Extension Link: [Open Portal]

Visa ID: V123456
Application ID: A789012
```

```
✅ Extension Submitted Successfully

Your visa extension has been submitted.

💳 Payment Required: Rp 1,500,000
⏰ Payment Deadline: 2026-06-20

[Pay Now Button]
```

**Testing:**
- [ ] Test notification delivery
- [ ] Test message formatting
- [ ] Test error notifications

**Deliverables:**
- Telegram notification system
- Notification templates
- User onboarding guide

---

#### Week 3-4: Email Notifications & History

**Email Notifications:**
- [ ] Configure SMTP client (Gmail/SendGrid)
- [ ] HTML email templates
- [ ] Send as alternative/backup to Telegram
- [ ] Include visa details and action links

**History Logging:**
- [ ] SQLite database setup
- [ ] Log all visa checks
- [ ] Log all extensions
- [ ] Log all notifications sent

**Dashboard (Basic):**
- [ ] Simple web page showing check history
- [ ] Display current visa status
- [ ] Show next scheduled check time
- [ ] Export logs as CSV

**Deliverables:**
- Email notification system
- History database
- Basic status dashboard

---

## 2026 Q4: Scalability & Enhancements (Jul-Dec)

**Goal:** Multi-user support and cloud deployment

### Phase 4.1: Multi-User Support (Jul-Aug)
**Status:** 📋 Backlog

- [ ] Database schema for multiple users
- [ ] User authentication system
- [ ] Separate visa data per user
- [ ] User management UI
- [ ] Per-user notification preferences

**Deliverables:**
- Multi-user database
- User management system

---

### Phase 4.2: Cloud Deployment (Sep-Oct)
**Status:** 📋 Backlog

- [ ] Docker containerization
- [ ] AWS Lambda deployment
- [ ] EventBridge scheduling (replace APScheduler)
- [ ] RDS for database (replace SQLite)
- [ ] CloudWatch logging

**Architecture:**

```
EventBridge (cron)
      ↓
  Lambda Function
      ↓
  ┌───────────────┐
  │ Visa Checker  │
  └───────────────┘
      ↓
  ┌───────────────┐
  │ RDS Database  │
  └───────────────┘
      ↓
  ┌───────────────┐
  │ SNS (Telegram)│
  └───────────────┘
```

**Cost Estimate:**
- Lambda: ~$1/month (1M requests free tier)
- RDS: ~$15/month (db.t3.micro)
- **Total: ~$16/month**

**Deliverables:**
- Docker image
- AWS deployment scripts
- Infrastructure as Code (Terraform/CDK)

---

### Phase 4.3: Web Dashboard (Nov-Dec)
**Status:** 📋 Backlog

- [ ] React frontend
- [ ] FastAPI backend
- [ ] User dashboard (visa status, check history)
- [ ] Admin dashboard (user management)
- [ ] Real-time notifications (WebSockets)

**Features:**
- 📊 Visa status overview
- 📅 Check history timeline
- 🔔 Notification preferences
- 📄 Document upload via web UI
- 💳 Payment tracking

**Tech Stack:**
- Frontend: React + TailwindCSS
- Backend: FastAPI + SQLAlchemy
- Hosting: Vercel (frontend) + AWS Lambda (backend)

**Deliverables:**
- Web dashboard
- Mobile-responsive UI
- User self-service portal

---

## Future Considerations (2027+)

### Advanced Features (Backlog)

**AI/ML Enhancements:**
- [ ] OCR for document data extraction (passport, photo)
- [ ] Predict best time to extend (based on historical processing times)
- [ ] Auto-categorize visa types

**Integrations:**
- [ ] Calendar integration (Google Calendar, iCal)
- [ ] WhatsApp notifications (via Twilio)
- [ ] Integration with travel apps (TripIt, etc.)

**Mobile App:**
- [ ] React Native mobile app
- [ ] Push notifications
- [ ] In-app document upload

**Compliance & Legal:**
- [ ] GDPR compliance for EU users
- [ ] Data encryption at rest
- [ ] Audit logging
- [ ] Terms of Service / Privacy Policy

---

## Milestones & Success Metrics

### Phase 1 (MVP) Success Criteria
**Target:** 2026-03-08

- ✅ 90%+ successful login (without CAPTCHA)
- ✅ 100% accurate visa status detection
- ✅ Successfully navigate to extension page
- ✅ Zero crashes in happy path
- ✅ 80%+ code coverage

**Definition of Done:**
- All Phase 1 tasks completed
- Manual testing successful
- Documentation complete
- Demo video created

---

### Phase 2 (Automation) Success Criteria
**Target:** 2026-04-30

- ✅ 95%+ successful form submission
- ✅ 100% document upload success
- ✅ Payment detection works reliably
- ✅ Zero false submissions (data validation)

**Definition of Done:**
- End-to-end extension flow automated (except payment)
- Integration tests passing
- User acceptance testing complete

---

### Phase 3 (Monitoring) Success Criteria
**Target:** 2026-06-30

- ✅ 30+ consecutive days of scheduled checks
- ✅ 99%+ notification delivery rate
- ✅ < 5 min notification latency
- ✅ Zero missed expiration warnings

**Definition of Done:**
- Scheduled checks running in production
- Notifications working (Telegram + Email)
- History logging functional
- Basic dashboard deployed

---

## Release Schedule

| Version | Target Date | Features | Status |
|---------|-------------|----------|--------|
| **v0.1.0** | 2026-02-08 | Documentation & Setup | 🚧 In Progress |
| **v0.2.0** | 2026-02-22 | Auth + Visa Checking | ⏳ Planned |
| **v1.0.0** | 2026-03-08 | **MVP Complete** | ⏳ Planned |
| **v1.1.0** | 2026-03-31 | Form Automation | ⏳ Planned |
| **v1.2.0** | 2026-04-30 | Document Upload + Payment | ⏳ Planned |
| **v2.0.0** | 2026-06-30 | **Scheduled Checks + Notifications** | ⏳ Planned |
| **v3.0.0** | 2026-12-31 | Cloud Deployment + Dashboard | 📋 Backlog |

---

## Risk Mitigation

### High-Priority Risks

| Risk | Impact | Mitigation | Owner |
|------|--------|------------|-------|
| **Portal structure change** | High | Version DOM selectors, test regularly | Dev Team |
| **CAPTCHA becomes harder** | Medium | Implement 2Captcha fallback | Dev Team |
| **Session expiry issues** | Medium | Retry logic, fresh login | Dev Team |
| **Payment automation blocked** | Low | Keep manual payment (acceptable) | Product |

### Monitoring

- Weekly checks of portal structure (manual)
- Automated tests run on real portal (nightly)
- Alert on consecutive failures (3+ in a row)

---

## Team & Resources

### Current Team
- **Developer:** Denis Osipov (Full-stack)
- **Tester:** Manual testing by developer
- **Designer:** N/A (CLI/automation focused)

### Budget
- **Phase 1 (MVP):** $0 (local execution)
- **Phase 2 (Automation):** $0-10 (2Captcha if needed)
- **Phase 3 (Monitoring):** $0-5 (Telegram bot free, email via Gmail)
- **Phase 4 (Cloud):** ~$16/month (AWS infrastructure)

---

## Dependencies & Blockers

### Current Blockers (Phase 1)
- None identified

### Future Dependencies (Phase 2+)
- Access to test visa account (for form testing)
- Test payment flow (may require real payment)
- Telegram bot approval (usually instant)

---

## Feedback & Iteration

### User Feedback Loop
- After MVP: Share with 2-3 beta testers
- Collect feedback on:
  - Ease of setup
  - Reliability of checks
  - Usefulness of notifications
  - Missing features

### Iteration Plan
- Bi-weekly reviews of progress
- Monthly roadmap updates
- Quarterly strategy review

---

## Contact & Updates

**Project Owner:** Denis Osipov
**Status Updates:** See [progress.md](progress.md)
**Issue Tracking:** GitHub Issues (if repository public)

---

*Last Updated: 2026-02-01*
*Next Review: 2026-03-01 (after MVP completion)*
