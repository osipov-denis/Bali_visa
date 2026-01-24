# Product Requirements Document: Visa Assistant Bot

**Version:** 1.0
**Date:** 2026-01-24
**Status:** Ready for Development ✅
**Owner:** PM + Федор (IT Manager)

**🌐 Документация на русском:**
- 📖 [README_RU.md](README_RU.md) - Краткое описание проекта (Russian)
- 📋 [PRD_RU.md](PRD_RU.md) - Полный PRD на русском (в процессе перевода)

**📚 Дополнительные документы:**
- 🔍 [CODE_INVENTORY.md](CODE_INVENTORY.md) - Анализ готового кода
- 🧪 [TDD_SPECS.md](TDD_SPECS.md) - Спецификации тестов
- 📊 [progress.txt](progress.txt) - Журнал прогресса
- ✅ [PROJECT_SETUP_COMPLETE.md](PROJECT_SETUP_COMPLETE.md) - Статус подготовки

---

## 1. Overview

### 1.1 Problem Statement

Digital nomads and travelers face significant friction when applying for visas:
- **Manual form filling**: 30-60 minutes of repetitive data entry per visa application
- **Document requirements**: Unclear photo/ticket requirements lead to rejections
- **Tracking complexity**: Multiple visas expire at different times, easy to miss deadlines
- **Overstay penalties**: Indonesia charges $35/day + deportation risk for expired visas
- **Group applications**: Families waste hours submitting multiple identical forms

### 1.2 Solution

**Visa Assistant Bot** - Telegram bot that automates visa applications end-to-end:

1. **5-minute application**: Scan passport → Upload photo → Get dummy ticket → Submit (fully automated)
2. **OCR magic** (WOW factor): Extract passport data in ≤20 seconds without manual typing
3. **Auto-submission**: Bot fills forms, solves CAPTCHAs, uploads documents automatically
4. **Proactive monitoring**: Smart notifications 15/7/3 days before expiry
5. **Batch mode**: Submit for entire family in one session
6. **One-click extensions**: Reuse saved data, just upload new ticket

### 1.3 Target Audience

**Primary:** Russian-speaking digital nomads (Russia, CIS countries)
- Active Telegram users
- Traveling to popular destinations (Indonesia, India, Thailand, Vietnam, Egypt)
- Value speed and convenience over manual processes
- Willing to pay small fee ($0-1) for automation

**Characteristics:**
- Tech-savvy (comfortable with bots)
- Frequent travelers (need multiple visas/extensions)
- Budget-conscious (avoid expensive visa agencies)
- Community-driven (share recommendations)

### 1.4 Value Proposition

**For Users:**
- ⏱️ **Save 50+ minutes** per visa application
- 🎯 **95% automation** - passport scan → payment link in 5 minutes
- 🔔 **Never miss expiry** - smart notifications prevent overstay penalties
- 👨‍👩‍👧‍👦 **Family-friendly** - batch mode for groups up to 10 people
- 💰 **Free/cheap** - $0-1 service fee vs $50-100 visa agencies

**For Business:**
- Large user base through viral growth (referrals)
- Upsell opportunities: extensions, dummy tickets, future services
- Low operational cost ($10 per 1000 users target)
- Scalable automation (AI-assisted development)

### 1.5 Key Differentiators

| Feature | Visa Agencies | Manual Application | **Our Bot** |
|---------|---------------|-----------------------|------------|
| Application time | 2-3 days | 30-60 min | **5 min** |
| Cost | $50-100 | $0 | **$0-1** |
| Passport OCR | ❌ Manual | ❌ Manual | **✅ Auto (20s)** |
| CAPTCHA solving | Manual | Manual | **✅ Auto** |
| Expiry tracking | ❌ | ❌ | **✅ Smart alerts** |
| Extensions | New application | New application | **✅ One-click** |
| Batch mode | ❌ | ❌ | **✅ Up to 10** |
| Availability | Business hours | 24/7 | **24/7** |

---

## 2. Business Goals & Success Metrics

### 2.1 Business Goals

#### Primary Goal: User Acquisition
Build large customer base through exceptional UX and viral growth.

**Strategy:**
- Free/ultra-cheap first visa ($0-1 service fee)
- "WOW moment" with 20-second passport OCR
- Referral incentives (future feature)
- Community word-of-mouth in digital nomad groups

#### Secondary Goal: Monetization Through Upsells
Earn revenue from repeat usage and additional services.

**Revenue Streams:**
1. **Visa extensions** - Most profitable, users already trust the bot
2. **Dummy tickets** - $10 per temporary flight booking
3. **Future services** - Travel insurance, hotel bookings, SIM cards
4. **Premium tier** - Priority processing, concierge support (future)

**Note:** Initial visa submission kept free/minimal to maximize user acquisition.

#### Tertiary Goal: Market Validation
Prove product-market fit for expansion to more countries and services.

**Validation Metrics:**
- Willingness to pay after first free visa
- Extension rate (% users who extend vs leave country)
- Referral rate (organic growth coefficient)

### 2.2 Success Metrics

#### North Star Metric
**Visa applications successfully submitted** - measures core product value delivery.

#### Key Performance Indicators (KPIs)

**User Acquisition (Month 1-2):**
| Metric | Target (Week 1) | Target (Week 4) | Target (Week 8) |
|--------|-----------------|-----------------|-----------------|
| Total users | 50 | 500 | 2,000 |
| Active users (7-day) | 20 | 200 | 800 |
| Visa applications | 10 | 150 | 600 |

**Engagement:**
| Metric | Target | Measurement |
|--------|--------|-------------|
| Application completion rate | >80% | Users who start → complete payment |
| OCR success rate | >90% | Passports successfully recognized |
| Auto-submission success | >85% | Applications submitted without manual fallback |
| Time to application | <7 min | From /start to payment link (P95) |

**Retention:**
| Metric | Target | Measurement |
|--------|--------|-------------|
| Extension rate | >40% | Users who extend vs total active visas |
| Willingness to pay | >30% | Users who pay for 2nd+ service after free first visa |
| Referral rate | >20% | Users who invite friends |

**Product Quality:**
| Metric | Target | Measurement |
|--------|--------|-------------|
| Bot uptime | >99% | Measured via health checks |
| OCR processing time | <20s (P95) | Passport scan to results |
| Auto-submission time | <5 min (P95) | Full application process |
| Error rate | <5% | Failed applications / total attempts |

**Business:**
| Metric | Target (Month 3) | Measurement |
|--------|------------------|-------------|
| Revenue | $500 | From extensions + dummy tickets |
| Cost per user | <$0.10 | Hosting + 2captcha + services |
| Customer Acquisition Cost | <$2 | Marketing spend / new users |
| Lifetime Value | >$10 | Average revenue per user over 6 months |

### 2.3 Go/No-Go Criteria (8 Weeks Post-Launch)

**Success (Continue Development):**
- ✅ >500 total users
- ✅ >80% application completion rate
- ✅ >25% willingness to pay for 2nd service
- ✅ <10% error rate on submissions

**Pivot (Adjust Strategy):**
- ⚠️ 200-500 users - Investigate growth blockers
- ⚠️ 60-80% completion - Improve UX/onboarding
- ⚠️ 10-25% willingness to pay - Reassess pricing/value
- ⚠️ 10-20% error rate - Stabilize automation

**Kill (Stop Development):**
- ❌ <200 users - No product-market fit
- ❌ <60% completion - Fundamental UX issues
- ❌ <10% willingness to pay - No monetization path
- ❌ >20% error rate - Automation not viable

### 2.4 Monetization Model

#### Phase 1: User Acquisition (Months 1-2)
- First visa: **$0-1** (at cost or free)
- Goal: Maximize user base and trust

#### Phase 2: Upsells (Months 2+)
- Extensions: **$0-1** service fee (user pays official $35 to government)
- Dummy tickets: **$10** per booking
- Additional country visas: **$0-1** per application

#### Phase 3: Premium Services (Months 4+)
- Priority processing: **$5** (faster queue)
- Concierge support: **$10/month** (personal assistance)
- Multi-visa bundles: **$20** (3+ countries, discounted)

**Revenue Projection (Conservative):**

| Month | Users | Extensions | Dummy Tickets | Revenue |
|-------|------:|----------:|------------:|--------:|
| 1 | 100 | 10 | 5 | $100 |
| 2 | 500 | 80 | 30 | $380 |
| 3 | 1,500 | 300 | 120 | $1,500 |
| 6 | 5,000 | 1,200 | 500 | $6,200 |

**Assumptions:**
- 40% extension rate
- 20% dummy ticket usage
- $1 avg service fee
- $10 dummy ticket price

---

## 3. MVP Scope & Roadmap

### 3.1 MVP Definition (2-4 Weeks)

**Goal:** Deliver end-to-end automated visa application for Indonesia with WOW factor (OCR) and retention mechanism (notifications + extensions).

**Must-Have Features:**

#### Core Flow (Critical Path)
1. ✅ **Bot onboarding** - /start, language selection (RU/EN), mode selection
2. ✅ **Passport OCR** - Scan passport, extract data in ≤20s, confirm/edit
3. ✅ **Country selection** - Choose Indonesia (primary), show other options
4. ✅ **Document upload** - Photo for visa, return flight ticket
5. ✅ **Auto-submission** - Playwright automation, CAPTCHA solving, form filling
6. ✅ **Payment** - Link to official visa payment, credential storage
7. ✅ **Status tracking** - View current visa status, days remaining
8. ✅ **Expiry notifications** - Push notifications 15/7/3 days before expiry
9. ✅ **Visa extension** - One-click extension with saved data
10. ✅ **Batch mode** - Group applications for 2-10 people
11. ✅ **Data management** - View saved data, delete all (GDPR)
12. ✅ **Support** - Help menu, contact visa agency partner
13. ✅ **Dummy tickets** - Get temporary flight booking ($10)

#### Technical Infrastructure
14. ✅ **PostgreSQL database** - User data, visas, applications, groups
15. ✅ **Redis cache** - OCR results, sessions, rate limiting
16. ✅ **Scheduler service** - Cron job for notifications and status checks
17. ✅ **Docker setup** - All services containerized
18. ✅ **CI/CD pipeline** - Automated build, test, deploy
19. ✅ **Basic logging** - Structured logs for debugging

### 3.2 Out of MVP Scope

**Explicitly NOT in MVP (Post-MVP):**

#### Features
- ❌ **Additional countries** - India, Thailand, Vietnam, Egypt (unless time permits after Indonesia is stable)
- ❌ **Customs declaration** - Indonesia customs form automation
- ❌ **Referral program** - Invite friends, earn rewards
- ❌ **Payment integration** - Accept payments in-bot (use external links)
- ❌ **Advanced monitoring** - Grafana, Prometheus, Sentry (manual logs suffice for MVP)
- ❌ **Multiple languages** - Only RU/EN in MVP
- ❌ **Voice/video support** - Text-only interface
- ❌ **Mobile app** - Telegram bot only
- ❌ **Data export** - JSON/PDF export of user data
- ❌ **Visa appointment booking** - Only application submission
- ❌ **Travel insurance** - Future upsell
- ❌ **Hotel booking** - Future integration

#### Technical
- ❌ **Horizontal scaling** - Single instance sufficient for MVP
- ❌ **Advanced security** - Basic auth, no penetration testing yet
- ❌ **Comprehensive testing** - Unit tests only for critical paths (60% coverage target)
- ❌ **Performance optimization** - Basic optimization, no CDN/caching layers
- ❌ **Disaster recovery** - Daily backups, no hot failover
- ❌ **Multi-region deployment** - Single VPS in one region

### 3.3 Conditional Features (If Time Permits)

**Priority if MVP completes early:**

1. **India e-Visa** (3 days) - High demand, similar to Indonesia
2. **Thailand e-Visa** (3 days) - Popular destination
3. **Vietnam e-Visa** (2 days) - Easy implementation
4. **Egypt e-Visa** (2 days) - Growing demand
5. **Customs declaration Indonesia** (1 day) - Low effort, high value

**Decision criteria:** Complete these ONLY if Indonesia flow is stable (>85% success rate) and core metrics are healthy.

### 3.4 MVP Development Phases

#### Week 1: Foundation (Days 1-7)
**Goal:** Database, core infrastructure, basic bot

- [ ] **Day 1-2:** Database schema + migrations (Alembic)
- [ ] **Day 2-3:** Telegram bot scaffold (handlers, ConversationHandler)
- [ ] **Day 3-4:** OCR integration (async wrapper for existing code)
- [ ] **Day 4-5:** Redis setup, session management
- [ ] **Day 5-7:** Docker Compose, basic CI/CD

**Deliverable:** Bot responds to /start, can scan passport and save to DB.

#### Week 2: Automation & Integration (Days 8-14)
**Goal:** Auto-submission working end-to-end

- [ ] **Day 8-9:** Playwright automation (integrate existing EvisaParser)
- [ ] **Day 9-10:** CAPTCHA solving (2captcha integration)
- [ ] **Day 10-11:** Temporary email (mail.tm)
- [ ] **Day 11-12:** Complete visa submission flow
- [ ] **Day 12-13:** Error handling, retry logic
- [ ] **Day 13-14:** Testing & bug fixes

**Deliverable:** User can submit Indonesia visa application fully automated.

#### Week 3: Extensions & Notifications (Days 15-21)
**Goal:** Retention features working

- [ ] **Day 15-16:** Visa status tracking
- [ ] **Day 16-17:** Extension flow (reuse saved data)
- [ ] **Day 17-18:** Scheduler service (cron for notifications)
- [ ] **Day 18-19:** Push notifications (15/7/3 day alerts)
- [ ] **Day 19-20:** Batch mode (group applications)
- [ ] **Day 20-21:** Dummy ticket integration

**Deliverable:** Full lifecycle - application → status → notification → extension.

#### Week 4: Polish & Launch (Days 22-28)
**Goal:** Production-ready, stable

- [ ] **Day 22-23:** UI/UX polish, error messages, help text
- [ ] **Day 23-24:** Data management (view/delete)
- [ ] **Day 24-25:** Support integration (visa agency chat)
- [ ] **Day 25-26:** Load testing, performance optimization
- [ ] **Day 26-27:** Security review, logging audit
- [ ] **Day 27-28:** Staging deployment, final testing
- [ ] **Day 28:** Production launch 🚀

**Deliverable:** Live bot with first 10 real users.

### 3.5 Post-MVP Roadmap (Months 2-6)

#### Month 2: Stabilization & Growth
- Fix bugs from real user feedback
- Optimize OCR accuracy (add 4th engine if needed)
- Add India e-Visa (high demand)
- Improve error handling

**Goal:** 500 users, >85% success rate

#### Month 3: Feature Expansion
- Add Thailand, Vietnam, Egypt e-Visas
- Customs declaration automation
- Referral program (viral growth)
- In-app payment integration

**Goal:** 1,500 users, 3+ countries supported

#### Month 4-6: Scale & Monetize
- Premium tier (priority processing)
- Advanced monitoring (Grafana, Sentry)
- Multi-language support (add 3+ languages)
- Travel insurance upsell
- Hotel booking integration
- Mobile app (React Native)

**Goal:** 5,000+ users, $5,000+ monthly revenue

### 3.6 Technical Debt Management

**Acceptable in MVP (will fix post-launch):**
- ✅ 60% test coverage (vs 80% ideal)
- ✅ Manual monitoring via logs (vs full Grafana stack)
- ✅ Hardcoded selectors in Playwright (vs dynamic selectors)
- ✅ Basic error messages (vs user-friendly explanations)
- ✅ No horizontal scaling (single instance)

**Not acceptable (must fix before launch):**
- ❌ Security vulnerabilities (SQL injection, XSS, etc.)
- ❌ Unencrypted sensitive data (passwords, passport scans)
- ❌ Missing input validation
- ❌ No database backups
- ❌ Broken critical paths (OCR, submission, payment)

### 3.7 Success Criteria for MVP Launch

**Go-Live Checklist:**

- [ ] End-to-end flow works for 10 test users (>90% success rate)
- [ ] OCR accuracy >85% on diverse passport samples
- [ ] Auto-submission completes in <5 minutes (P95)
- [ ] No critical bugs in issue tracker
- [ ] Database backups automated (daily)
- [ ] Secrets not committed to Git
- [ ] Basic logging in place
- [ ] CI/CD pipeline deploys successfully
- [ ] Health checks working
- [ ] Support channel ready (visa agency contact)

**Soft Launch (Week 4):**
- Invite 10-20 digital nomads from personal network
- Monitor closely for 48 hours
- Fix critical bugs immediately
- Collect feedback

**Public Launch (Week 5+):**
- Post in digital nomad communities (Reddit, Facebook groups, Telegram channels)
- Announce on social media
- Monitor metrics daily
- Iterate based on feedback

---

## 4. User Flows & Requirements

### 4.1 Core User Flows Overview

This section defines the primary user journeys and functional requirements for the Visa Assistant Bot.

**Primary Flows:**

1. **Onboarding & Passport OCR** - User starts the bot, selects mode (individual/group), uploads passport, reviews OCR results
2. **Visa Application** - User selects destination country, uploads required documents, bot auto-submits application
3. **Visa Extension** - User extends existing visa using saved data
4. **Visa Status & Notifications** - User monitors visa status and receives expiration alerts
5. **Batch Mode** - User submits visa applications for multiple people (family/group)
6. **Data Management** - User views, exports, or deletes personal data

---

### 4.2 Main User Journey Diagram

```mermaid
flowchart TB
    START([👤 User opens bot]) --> ONBOARD[Onboarding]

    subgraph ONBOARD[1. ONBOARDING]
        A1[/start command] --> A2{Language?}
        A2 -->|RU| A3[Russian Interface]
        A2 -->|EN| A4[English Interface]
        A3 & A4 --> A5{Mode?}
        A5 -->|Individual| A6[Single passport]
        A5 -->|Group| A7[Batch mode]
    end

    subgraph OCR[2. PASSPORT OCR]
        A6 --> B1[Upload passport photo]
        A7 --> B2[Upload N passports]
        B1 & B2 --> B3[OCR Processing]
        B3 --> B4[Review & Confirm]
    end

    subgraph APPLY[3. VISA APPLICATION]
        B4 --> C1[Select country]
        C1 --> C2[Upload photo]
        C2 --> C3{Need flight ticket?}
        C3 -->|Yes| C4[Get dummy ticket]
        C3 -->|No| C5[Upload own ticket]
        C4 & C5 --> C6[Auto-submit application]
        C6 --> C7[Payment]
    end

    subgraph STATUS[4. STATUS & MONITORING]
        C7 --> D1[Visa issued]
        D1 --> D2[Track status]
        D2 --> D3{Days remaining?}
        D3 -->|15 days| D4[Notification]
        D3 -->|7 days| D5[Warning]
        D3 -->|3 days| D6[Urgent alert]
        D4 & D5 & D6 --> D7{Extend?}
        D7 -->|Yes| EXTEND
    end

    subgraph EXTEND[5. EXTENSION]
        E1[Use saved data] --> E2[Upload new ticket]
        E2 --> E3[Auto-submit extension]
        E3 --> E4[Payment]
        E4 --> D1
    end

    D7 -->|No| END([End])

    style ONBOARD fill:#e8f5e9
    style OCR fill:#e3f2fd
    style APPLY fill:#fff3e0
    style STATUS fill:#f3e5f5
    style EXTEND fill:#fce4ec
```

---

### 4.3 User Stories

User stories follow the INVEST principles (Independent, Negotiable, Valuable, Estimatable, Small, Testable).

**Priority Legend:**
- **[MVP]** - Must have for initial launch (2-4 weeks)
- **[P1]** - High priority, post-MVP
- **[P2]** - Nice to have

---

#### Flow 1: Onboarding & Passport OCR

#### **US-001: Bot Startup and Welcome** [MVP]

**As a** new user
**I want to** start the bot with /start command and see a welcome message
**So that** I understand what the bot can do and how to begin

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I am a new user
When I send /start command
Then I see welcome message with bot capabilities
And I see language selection (RU/EN)
And I see mode selection (Individual/Group)

Given I am a returning user
When I send /start command
Then I see "Welcome back" message
And I see main menu with my active visas
```

*Technical:*
- Response time: ≤ 2 seconds
- User record created in PostgreSQL with telegram_id, username, language, created_at
- Bot handles rate limiting (max 30 messages/sec per user)

**UI Mock:**

```
🌴 Welcome to Visa Assistant!

I help you:
• 📸 Apply for visa in 5 minutes
• 🔔 Track visa expiration
• 🔄 Extend visa on time

🌐 Choose language:
[🇷🇺 Русский]  [🇬🇧 English]
```

```
👋 Welcome back, Ivan!

Your active visas:
• 🇮🇩 Indonesia: 52 days left ✅

[🚀 New Visa]  [📊 My Status]  [⚙️ Settings]
```

**Edge Cases:**
- User starts bot multiple times → show main menu
- Bot was blocked then unblocked → restore user state
- Username changed → update in database

---

#### **US-002: Mode Selection (Individual vs Group)** [MVP]

**As a** user
**I want to** choose between individual and group application
**So that** I can apply for one person or multiple people at once

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have selected language
When I choose mode
Then I see two options: "Individual" and "Group"

Given I select "Individual"
Then I proceed to single passport upload

Given I select "Group"
Then I am asked "How many people?" (2-10)
And I proceed to batch mode flow
```

*Technical:*
- Mode stored in session state
- Batch mode supports 2-10 participants
- Each participant tracked separately in database

**UI Mock:**

```
👥 Visa application for:

[👤 One person]  [👨‍👩‍👧‍👦 Family/Group]
```

---

#### **US-003: Passport OCR Scanning** [MVP]

**As a** user
**I want to** upload passport photo and get auto-recognized data in ≤20 seconds
**So that** I don't need to type data manually (WOW effect)

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I am in passport upload step
When I see instructions
Then I see supported formats (JPG, PNG, PDF)
And I see photo requirements (good lighting, no glare, MRZ visible)

Given I upload passport photo
When OCR processing starts
Then I see progress bar with status
And I see estimated time remaining
And processing completes in ≤20 seconds

Given OCR completes successfully
Then I see extracted data: Full name, passport number, birth date, nationality, gender, expiry date
And I see confidence score (%)
And I have options: "Confirm", "Edit", "Re-upload"
```

*Technical:*
- OCR engines: EasyOCR + Tesseract + PassportEye (parallel processing)
- Processing time: ≤20 seconds (P95)
- Minimum confidence score: 85%
- MRZ (Machine Readable Zone) parsing with checksum validation
- Supported formats: JPG, PNG, PDF (max 10MB)
- Image preprocessing: deskew, contrast enhancement, noise reduction

**UI Mock:**

```
📸 Upload passport photo

Requirements:
• Photo page with your picture
• Good lighting, no glare
• MRZ zone visible (bottom lines)
• Formats: JPG, PNG, PDF (max 10MB)

[📷 Take Photo]  [📁 From Gallery]
```

```
⏳ Scanning passport...

████████████░░░░░░░░ 60%

🔍 EasyOCR: ✅ 94% confidence
🔍 Tesseract: ⏳ Processing...
🔍 MRZ Parser: ✅ Valid checksum

Estimated: 8 seconds remaining
```

```
✅ Passport scanned in 18 sec!

📋 Recognized data:
┌────────────────────────────────┐
│ 👤 Name: IVANOV IVAN PETROVICH │
│ 🔢 Passport: 75 1234567        │
│ 📅 Birth: 15.03.1990           │
│ 🌍 Nationality: RUS            │
│ ⚧ Gender: M                     │
│ 📅 Valid until: 20.05.2030     │
└────────────────────────────────┘

Recognition accuracy: 94% ✅

[✅ Confirm]  [✏️ Edit]  [📷 Re-upload]
```

**Edge Cases:**
- Low confidence (<85%) → offer manual entry with pre-filled fields
- MRZ checksum invalid → flag for manual review
- Multiple passports detected → ask user to crop to one passport
- File too large (>10MB) → compression or rejection
- Unsupported language → attempt transliteration + manual correction

---

#### **US-004: Data Confirmation and Editing** [MVP]

**As a** user
**I want to** review and correct OCR results
**So that** my visa application has accurate information

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I see OCR results
When I click "Confirm"
Then data is saved to database
And I proceed to country selection

Given I click "Edit"
Then I see inline editor for each field
And I can modify any field
And I see field validation (passport format, date format, etc.)

Given I click "Re-upload"
Then I return to photo upload step
And previous data is discarded
```

*Technical:*
- Field validation: passport number format, date ranges, name format (Latin chars only)
- Changes logged for audit trail
- Edited fields marked in database (for quality improvement)

**UI Mock:**

```
✏️ Editing: Full Name

Current value:
IVANOV IVAN PETROVICH

Enter correct value:
_____________________________

[✅ Save]  [❌ Cancel]
```

**Edge Cases:**
- Invalid format entered → show error and validation rules
- User cancels edit → restore original OCR value
- Cyrillic name → auto-transliterate + ask for confirmation

---

#### **US-027: Language Selection** [MVP]

**As a** user
**I want to** switch interface language
**So that** I can use the bot in my preferred language

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I am at any point in the bot
When I access Settings menu
Then I see "Language" option
And I can choose between Russian and English

Given I change language
Then all messages are immediately shown in new language
And my choice is saved permanently
```

*Technical:*
- Supported languages: RU, EN
- Language stored in user profile
- All UI strings externalized (i18n ready)

**UI Mock:**

```
⚙️ Settings

🌐 Language: Русский
[Change to English]

📊 My Data
🗑️ Delete All Data
```

---

#### Flow 2: Visa Application (Indonesia e-Visa B211A)

#### **US-005: Country Selection** [MVP]

**As a** user with confirmed passport data
**I want to** select destination country
**So that** I get the right visa application form

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have confirmed passport data
When I reach country selection
Then I see list of supported countries with flags, auto-processing badge, and price

Given my nationality is Russian
Then I see countries available for Russian citizens:
  - Indonesia (Auto, $35)
  - India (Auto, $25)
  - Thailand (Auto, $35)
  - Vietnam (Auto, $25)
  - Egypt (Auto, $25)

Given I select a country
Then I proceed to that country's visa flow
```

*Technical:*
- Country availability filtered by user's nationality (from passport)
- Pricing fetched from configuration (easy to update)
- "Auto" badge indicates bot can auto-submit

**UI Mock:**

```
🌏 Select destination country

Your nationality: 🇷🇺 Russia (from passport)

Popular destinations:
┌────────────────────────────────────┐
│ 🇮🇩 Indonesia    │ 🤖 Auto │ $35   │
│ 🇮🇳 India        │ 🤖 Auto │ $25   │
│ 🇹🇭 Thailand      │ 🤖 Auto │ $35   │
│ 🇻🇳 Vietnam      │ 🤖 Auto │ $25   │
│ 🇪🇬 Egypt        │ 🤖 Auto │ $25   │
└────────────────────────────────────┘

[🔍 All Countries]  [📞 Complex Visa Help]
```

---

#### **US-006: Photo Upload for Visa** [MVP]

**As a** user
**I want to** upload my photo meeting visa requirements
**So that** my visa application is accepted

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I am in photo upload step
Then I see photo requirements for selected country

Given I upload a photo
When photo is validated
Then I see success or error with specific issue

Given photo passes validation
Then I can proceed to next step
```

*Technical:*
- Photo validation: white/light background, face size 70-80%, min 600x600px, JPG/PNG
- Basic face detection (OpenCV) to check composition
- Max file size: 5MB

**UI Mock:**

```
📸 Visa Photo

Requirements for 🇮🇩 Indonesia:
┌────────────────────────────────────┐
│ ✓ White or light background       │
│ ✓ Face covers 70-80% of frame     │
│ ✓ Looking straight at camera      │
│ ✓ No headwear (except religious)  │
│ ✓ No glasses (if possible)        │
│ ✓ Min 600×600 px                  │
│ ✓ Format: JPG or PNG              │
└────────────────────────────────────┘

[📷 Take Photo]  [📁 From Gallery]
```

**Edge Cases:**
- Background not white → warning but allow
- Face too small → error, must re-upload
- File corrupted → error with retry

---

#### **US-007: Flight Ticket Upload** [MVP]

**As a** user
**I want to** upload my return flight ticket or indicate I don't have one
**So that** I can proceed with visa application

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I am in flight ticket step
Then I see explanation why ticket is needed
And I see options: "Upload existing ticket" or "Get temporary ticket"

Given I select "Upload existing ticket"
Then I upload PDF/JPG of my booking
And bot validates it shows return flight

Given I select "Get temporary ticket"
Then I proceed to dummy ticket flow (US-028)
```

*Technical:*
- Accepted formats: PDF, JPG, PNG
- Basic validation: file readable, contains date/flight number patterns

**UI Mock:**

```
✈️ Return Flight Ticket

Visa requires proof of return flight from Indonesia.

Do you have a ticket?

[📄 Yes, upload ticket]  [❌ No, need help]
```

```
🎫 Don't have a return ticket?

Options:
1️⃣ Get temporary ticket
   → Dummy ticket service ($10)
   [🔗 Get Temporary Ticket]

2️⃣ Buy real ticket
   → Aviasales, Skyscanner
   [🔗 Open Aviasales]

3️⃣ Learn more
   [ℹ️ About flight requirements]
```

---

#### **US-028: Dummy Ticket Service** [MVP]

**As a** user without a return flight ticket
**I want to** obtain a temporary ticket through the bot
**So that** I can complete my visa application

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I select "Get temporary ticket"
When I enter travel dates and route
Then bot generates temporary ticket via partner service
And I receive PDF ticket valid for visa application
And I am charged $10

Given ticket is generated
Then ticket is automatically attached to my visa application
```

*Technical:*
- Integration with dummy ticket service API (e.g., dummyticket.com or similar)
- Ticket validity: 48-72 hours (sufficient for visa processing)
- Auto-attachment to visa application
- Payment via bot's payment provider

**UI Mock:**

```
🎫 Temporary Ticket Service

We'll create a valid return flight booking for your visa.

📅 Outbound date: [Select date]
📅 Return date: [Select date]

Route:
From: [Your city]
To: Bali (DPS)

💰 Cost: $10
⏱️ Valid: 48 hours

[✅ Generate Ticket]
```

---

#### **US-008: Auto-Submit Visa Application** [MVP]

**As a** user with all documents ready
**I want** the bot to automatically submit my visa application
**So that** I don't need to fill forms manually

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have provided all required documents
When I confirm submission
Then bot shows real-time progress of auto-submission
And bot creates temporary email (if user didn't provide own)
And bot fills all forms on visa website
And bot solves CAPTCHA automatically
And bot uploads all documents
And bot submits application

Given submission succeeds
Then I receive payment link for visa
And I receive email/password credentials
And bot saves application reference number

Given submission fails
Then I see specific error message
And bot offers retry or manual submission option
```

*Technical:*
- Automation tool: Playwright (decided for MVP)
- CAPTCHA solver: 2captcha.com
- Temporary email: mail.tm or similar (if user doesn't provide own)
- Processing time target: 2-5 minutes
- Retry logic: up to 3 attempts with exponential backoff
- Error logging and alerts to support team

**UI Mock:**

```
🤖 Auto-submitting visa application...

████████████████░░░░░░░░░░░░░░ 45%

✅ Created account
✅ Filled personal data
✅ Uploaded passport
⏳ Solving CAPTCHA...
⬜ Uploading photo
⬜ Uploading ticket
⬜ Submitting application

Estimated time: 2-3 minutes
Do not close the bot.
```

```
🎉 Application submitted successfully!

📧 Email: auto_xyz123@mail.tm
🔑 Password: ••••••••
   [👁️ Show password]

📝 Application ID: IND123456789

💳 Next step: Pay for visa

[💳 Pay $35 Now]

⚠️ Save email and password!
   You'll need them to check status on visa website.
```

**Edge Cases:**
- Website down → retry after 5min, notify user
- CAPTCHA fails → retry with different solver, escalate after 3 fails
- Form structure changed → alert team, offer manual submission link
- Payment page unreachable → provide direct link to visa website
- Session timeout → restart from last checkpoint

---

#### **US-009: Visa Payment** [MVP]

**As a** user with submitted application
**I want to** pay for my visa through the official payment link
**So that** my visa gets processed

**Acceptance Criteria:**

*Functional:*
```gherkin
Given application is submitted
When I receive payment link
Then I can click to pay on official visa website
And bot provides payment amount and instructions

Given I complete payment
Then I can notify bot that payment is done
And bot starts tracking application status
```

*Technical:*
- Payment handled by official visa website (not by bot)
- Bot provides deep link to payment page
- Optional: payment confirmation webhook if available

**UI Mock:**

```
💳 Visa Payment

Amount: $35 USD
Payment method: Credit/Debit card

You will be redirected to official Indonesia e-Visa payment page.

[💳 Proceed to Payment]

---

After payment:
[✅ I've completed payment]
```

**Edge Cases:**
- Payment fails → user can retry, bot keeps application reference
- User doesn't pay → reminder after 24h
- Payment verification unavailable → manual confirmation

---

#### **US-010: Customs Declaration (Indonesia)** [P1]

**As a** user traveling to Indonesia
**I want to** fill customs declaration through the bot
**So that** I can speed up border crossing

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have active Indonesia visa
When I request customs declaration
Then bot auto-fills personal data from passport
And bot uses standard answers for tourists
And bot generates QR code
And I can download PDF

Given I provide hotel address
Then declaration includes accommodation details
```

*Technical:*
- QR code generation with declaration data
- PDF export with official format
- Data auto-filled from existing passport info

---

#### Flow 3: Visa Extension

#### **US-011: Visa Extension** [MVP]

**As a** user with expiring Indonesia visa
**I want to** extend my visa through the bot
**So that** I can stay longer without leaving the country

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have active Indonesia visa
When visa has ≤30 days remaining
Then I see "Extend Visa" option in main menu

Given I start extension process
Then bot uses my saved passport data
And bot asks only for new return flight ticket
And bot auto-submits extension request

Given extension is submitted
Then I receive payment link
And extension is tracked separately from original visa

Given extension is approved
Then my visa expiry date is updated (+30 days)
And I am notified
```

*Technical:*
- Max extensions: 4 times × 30 days = 120 days total (Indonesia B211A rules)
- Extension counter tracked in database
- Uses same auto-submission flow as initial application
- Each extension is separate record in database

**UI Mock:**

```
🔄 Visa Extension

📋 Your saved data:
• Name: IVANOV IVAN PETROVICH
• Passport: 75 1234567

📊 Current visa:
• Issued: 15.01.2026
• Expires: 15.03.2026 (in 25 days)

🔢 Extensions used: 0 of 4

You can extend for +30 days.

Requirements:
• New return flight ticket
• Payment: $35

[📄 Upload new ticket]
```

**Edge Cases:**
- Max extensions reached (4) → inform user, suggest new visa
- Extension requested too early (>30 days remaining) → inform recommended timing
- Extension during processing → show pending status

---

#### **US-012: Extension History Tracking** [MVP]

**As a** user
**I want to** see my extension history and remaining extensions
**So that** I can plan my stay

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have extended visa at least once
When I view visa status
Then I see timeline of all extensions
And I see count of remaining extensions (max 4)

Given I reached max extensions (4)
Then "Extend" button is disabled
And I see message about new visa requirement
```

*Technical:*
- Extension history stored with dates and status
- Counter validation: max 4 extensions for B211A
- Timeline visualization in UI

**UI Mock:**

```
📊 Visa Timeline

🇮🇩 Indonesia B211A

Initial: 15.01 - 15.03.2026 (60 days) ✅
Ext 1:   15.03 - 15.04.2026 (30 days) ✅
Ext 2:   15.04 - 15.05.2026 (30 days) ⏳ Processing
Remaining extensions: 2 of 4

[🔄 Extend Again] (available after current extension approved)
```

---

#### Flow 4: Visa Status & Notifications

#### **US-013: Visa Status Dashboard** [MVP]

**As a** user
**I want to** check my current visa status
**So that** I know how many days remain

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have at least one visa
When I open "My Status" menu
Then I see all my visas (active, pending, expired)
And for each visa I see: country, type, issue date, expiry date, days remaining
And I see visual indicator: green (>15 days), yellow (7-15 days), red (<7 days)

Given I have multiple visas
Then I see them sorted by expiry date (soonest first)

Given I click on a visa
Then I see detailed information and options: extend, download, delete
```

*Technical:*
- Daily cron job recalculates days remaining
- Status color logic: green >15 days, yellow 7-15, red <7
- Supports multiple concurrent visas for different countries

**UI Mock:**

```
📋 My Visas

┌────────────────────────────────────┐
│  🇮🇩 Indonesia: e-Visa B211A       │
├────────────────────────────────────┤
│  ✅ Status: Active                 │
│  📅 Issued: 15.01.2026            │
│  ⏰ Expires: 15.03.2026           │
│  📆 Remaining: 52 days            │
│                                    │
│  ████████████████████░░░░ 87%     │
└────────────────────────────────────┘

[🔄 Extend]  [📥 Download]  [🔔 Notifications]
```

```
📋 My Visas

⚠️ 🇮🇩 Indonesia: 13 days left
✅ 🇹🇭 Thailand: 45 days left

[View Details]
```

---

#### **US-014: Expiration Notifications** [MVP]

**As a** user
**I want to** receive automatic reminders when my visa is expiring
**So that** I can extend it on time and avoid penalties

**Acceptance Criteria:**

*Functional:*
```gherkin
Given my visa has 15 days remaining
When daily check runs
Then I receive push notification: "⚠️ Visa expires in 15 days - consider extending"

Given my visa has 7 days remaining
Then I receive urgent notification: "🔴 Visa expires in 7 days - extend now!"

Given my visa has 3 days remaining
Then I receive critical alert: "🚨 URGENT: Visa expires in 3 days!"
And message includes penalty information

Given I click notification
Then I am taken to extension flow or visa status
```

*Technical:*
- Daily cron job checks all active visas
- Notification triggers: 15 days, 7 days, 3 days, 1 day
- Notifications via Telegram push
- User can configure notification preferences (enable/disable, custom thresholds)

**UI Mock:**

```
⚠️ Visa Expiration Reminder

Ivan, your visa expires in 15 days!

📅 Expiry date: March 15, 2026
🇮🇩 Country: Indonesia

Recommended: Start extension now to avoid queues.

[🔄 Extend Visa]  [⏰ Remind in 3 days]
```

```
🚨 CRITICAL: Visa expires in 3 days!

Ivan, immediate action required!

📅 Expiry: March 15, 2026
⏰ Remaining: 3 days

⚠️ Overstay penalty in Indonesia:
   $35/day + deportation risk

[🔄 EXTEND NOW]
```

**Edge Cases:**
- User already started extension → don't send notifications
- User disabled notifications → respect preference
- Visa already expired → send different message (overstay guidance)

---

#### **US-015: Download Visa Documents** [P1]

**As a** user
**I want to** download my visa approval and related documents
**So that** I can print or save them

**Acceptance Criteria:**

*Functional:*
```gherkin
Given my visa is approved
When I request download
Then I receive PDF with visa approval
And I receive all supporting documents (passport copy, photo, ticket)
And documents are bundled in ZIP file
```

*Technical:*
- PDF generation from visa data
- ZIP archive creation
- Documents served via Telegram file upload

---

#### Flow 5: Batch Mode (Family/Group Applications)

#### **US-016: Group Application Setup** [MVP]

**As a** user applying for multiple people
**I want to** submit visa applications for my family/group
**So that** I can handle everyone's visas in one session

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I select "Group" mode
When I start group application
Then I am asked "How many people?" with options 2-10

Given I enter participant count
Then bot creates group session
And bot guides me through uploading passports for each participant

Given I am uploading participant N
Then I see progress: "Participant N of X"
And I can review all participants before proceeding
```

*Technical:*
- Group session stored in database with unique group_id
- Each participant linked to group_id
- Max participants: 10
- All participants processed sequentially through OCR

**UI Mock:**

```
👨‍👩‍👧‍👦 Group Visa Application

How many people in your group?

[2] [3] [4] [5] [6+]
```

```
📦 Group: 3 people

Upload passports one by one:

1️⃣ Participant 1: ✅ IVANOV IVAN
2️⃣ Participant 2: ✅ IVANOVA MARIA
3️⃣ Participant 3: 📸 Awaiting upload

[📸 Upload passport #3]
```

**Edge Cases:**
- User exits mid-process → save progress, allow resume
- Duplicate passport detected → warn user
- Participant limit exceeded (>10) → show error

---

#### **US-017: Group Participant Management** [MVP]

**As a** user with group application
**I want to** review, edit, or remove participants
**So that** I can correct mistakes before submission

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I have added all participants
When I review group summary
Then I see table with all participants: name, passport, status

Given I want to edit participant
Then I can select participant and modify their data

Given I want to remove participant
Then I can delete them from group
And participant count is updated
```

*Technical:*
- CRUD operations on group participants
- Participant deletion soft-deletes from database
- Group summary table with editing capabilities

**UI Mock:**

```
📋 Group Summary

┌─────┬────────────────┬────────────┬────────┐
│  #  │ Name           │ Passport   │ Status │
├─────┼────────────────┼────────────┼────────┤
│  1  │ IVANOV IVAN    │ 75 123456  │ ✅ OK  │
│  2  │ IVANOVA MARIA  │ 75 123457  │ ✅ OK  │
│  3  │ IVANOV PETR    │ 75 123458  │ ✅ OK  │
└─────┴────────────────┴────────────┴────────┘

[✅ Confirm All]  [✏️ Edit]  [➕ Add More]
```

---

#### **US-018: Group Payment** [MVP]

**As a** user with group application
**I want to** see combined cost and pay once for everyone
**So that** I can handle payment efficiently

**Acceptance Criteria:**

*Functional:*
```gherkin
Given group applications are submitted
When I reach payment step
Then I see itemized cost breakdown
And I see total amount for all participants

Given I pay
Then payment is linked to all group applications
And all participants' applications are activated
```

*Technical:*
- Calculate total: visa_price × participant_count
- Single payment transaction for entire group
- Payment distributed to individual application records

**UI Mock:**

```
💰 Group Payment

Participants: 3
Visa cost: $35 per person

┌────────────────────────────┐
│ Visa fees: $35 × 3 = $105 │
│ Service fee: $0           │
│ ─────────────────────────  │
│ Total: $105               │
└────────────────────────────┘

[💳 Pay $105]
```

---

#### Flow 6: Data Management

#### **US-019: View Saved Data** [P1]

**As a** user
**I want to** see what personal data is stored
**So that** I can control my information

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I access "My Data" menu
Then I see my personal info: name, passport, birth date, nationality
And I see stored documents: passport scan, visa photo, tickets
And I see visa history
And I can edit or delete data
```

**UI Mock:**

```
📂 My Saved Data

👤 Personal Info:
• Name: IVANOV IVAN PETROVICH
• Passport: 75 1234567
• Birth: 15.03.1990
• Nationality: Russia

📎 Documents:
• 📸 Passport scan: ✅
• 📷 Visa photo: ✅
• ✈️ Flight ticket: ✅

📊 Visa History:
• 🇮🇩 Indonesia: active until 15.03.2026

[✏️ Edit]  [🗑️ Delete All]
```

---

#### **US-020: Delete Personal Data (GDPR)** [MVP]

**As a** user
**I want to** delete all my data from the bot
**So that** I can protect my privacy

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I request data deletion
When I confirm deletion
Then all personal data is removed from database
And all uploaded files are deleted from storage
And I receive confirmation

Given I start bot again after deletion
Then I am treated as new user
```

*Technical:*
- Hard delete from PostgreSQL (GDPR right to erasure)
- Delete all files from storage
- Deletion logged for compliance audit
- Irreversible action

**UI Mock:**

```
🗑️ Delete All Data

⚠️ Are you sure?

This will permanently delete:
• Personal information
• Uploaded documents
• Visa history
• Notification settings

This action CANNOT be undone!

[✅ Yes, delete everything]  [❌ Cancel]
```

```
✅ Data Deleted

All your data has been permanently removed.

Thank you for using Visa Assistant! 👋

You can restart anytime: /start
```

---

#### **US-021: Export Personal Data** [P2]

**As a** user
**I want to** export my data
**So that** I have a backup copy

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I request data export
Then I receive JSON file with all my data
And I receive ZIP with all documents
```

---

#### Additional Countries (Post-MVP or If Time Allows)

#### **US-022: India e-Visa** [P1]

**As a** user
**I want to** apply for India e-Tourist Visa
**So that** I can visit India legally

**Requirements:**
- Photo requirements stricter than Indonesia (white background, 2×2 inches, no glasses)
- Hotel booking confirmation required
- Processing time: 3-5 days

---

#### **US-023: Thailand VOA/e-Visa** [P1]

**As a** Russian citizen
**I want to** get information about Thailand visa options
**So that** I can choose the right option

**Options:**
- Visa-free (30 days, can extend +30 days for $60)
- Visa on Arrival (15 days, $35)
- e-Visa (60 days, $40)

---

#### **US-024: Vietnam e-Visa** [P1]

**Requirements:**
- Single/multiple entry
- 30 or 90 days
- $25
- Processing: 3 days

---

#### **US-025: Egypt e-Visa** [P1]

**Requirements:**
- Single ($25) or multiple entry ($60)
- 30 days validity
- Processing: 5-7 days
- Alternative: Visa on Arrival $25

---

#### **US-026: Complex Visas → Visa Agency** [P2]

**As a** user requesting complex visa (Schengen, USA, Canada, Australia)
**I want to** get connected with trusted visa agency
**So that** I can get professional help

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I select complex visa country
When bot cannot auto-process
Then I see message explaining why
And I see contact info for partner visa agency
And I can opt-in to share my data with agency
```

---

#### **US-029: Support & Help** [MVP]

**As a** user
**I want to** get help when I have questions
**So that** I can resolve issues

**Acceptance Criteria:**

*Functional:*
```gherkin
Given I access Help menu
Then I see FAQ with common questions
And I see "Contact Support" button

Given I contact support
Then I am redirected to partner visa agency chat
And I can describe my issue
```

*Technical:*
- FAQ stored in bot configuration (easy to update)
- Support redirects to Telegram channel/chat with partner agency
- Optional: track support requests for analytics

**UI Mock:**

```
❓ Help & Support

Frequently Asked Questions:
• How long does visa processing take?
• Can I modify application after submission?
• What if my passport expires soon?
• Refund policy

[📖 View FAQ]

---

Need personal assistance?

[💬 Contact Visa Experts]
(Connects to friendly visa agency)
```

---

### 4.4 Non-Functional Requirements

**Performance:**
- OCR processing: ≤20 seconds (P95)
- Bot response time: ≤2 seconds for simple commands
- Auto-submission: 2-5 minutes per application
- System uptime: 99% (excluding planned maintenance)

**Security:**
- All data encrypted at rest (AES-256)
- TLS for all external API calls
- Passport images stored encrypted
- Session tokens expire after 24h inactivity
- GDPR compliant data deletion

**Scalability:**
- Support 1000 concurrent users
- PostgreSQL with connection pooling
- Async task queue for OCR and auto-submission jobs

**Usability:**
- Mobile-first design (Telegram native UI)
- Clear error messages with actionable steps
- Progress indicators for long operations
- Multilingual support (RU, EN)

**Reliability:**
- Auto-retry for failed API calls (up to 3 attempts)
- Graceful degradation if OCR fails (manual entry)
- Monitoring and alerting for system issues
- Daily database backups

---

### 4.5 Out of Scope (Post-MVP)

The following features are explicitly excluded from MVP and may be considered for future iterations:

- Additional countries beyond Indonesia (unless time permits India, Thailand, Vietnam, Egypt)
- Visa rejection appeal support
- Multi-currency payment options
- Voice/video call support
- Mobile app (native iOS/Android)
- Visa appointment booking
- Travel insurance integration
- Hotel booking integration
- In-app chat support (using external agency for MVP)
- Advanced analytics dashboard for users
- Referral/rewards program
- White-label solution for agencies

---

## 5. Technical Architecture

### 5.1 System Architecture Overview

```mermaid
flowchart TB
    subgraph USERS[Users]
        U1[👤 Telegram User]
    end

    subgraph TELEGRAM[Telegram Platform]
        TG[Telegram Bot API]
    end

    subgraph DOCKER[Docker Compose Stack]
        subgraph APP[Application Layer]
            BOT[Visa Bot Service<br/>Port: 8443]
            API[eVisa API Service<br/>Port: 8082]
            SCHED[Scheduler Service<br/>Cron]
        end

        subgraph DATA[Data Layer]
            PG[(PostgreSQL<br/>Port: 5432)]
            RD[(Redis<br/>Port: 6379)]
        end

        subgraph INFRA[Infrastructure]
            NGINX[Nginx<br/>Ports: 80/443]
        end
    end

    subgraph EXTERNAL[External Services]
        EVISA[evisa.imigrasi.go.id]
        CAPTCHA[2captcha.com]
        EMAIL[mail.tm]
        DUMMY[Dummy Ticket Service]
    end

    U1 -->|Webhook| TG
    TG <-->|HTTPS| NGINX
    NGINX <--> BOT
    BOT <--> API
    BOT <--> PG
    BOT <--> RD
    API <--> PG
    API <--> RD
    SCHED <--> PG
    SCHED --> BOT

    API -->|Playwright| EVISA
    API -->|Solve| CAPTCHA
    API -->|Create| EMAIL
    BOT -->|Request| DUMMY

    style USERS fill:#e3f2fd
    style DOCKER fill:#f3e5f5
    style EXTERNAL fill:#fff3e0
```

### 5.2 Technology Stack

#### Core Technologies
| Component | Technology | Version | Rationale |
|-----------|-----------|---------|-----------|
| **Language** | Python | 3.12+ | Team expertise, AI-assisted development, rich ecosystem |
| **Bot Framework** | python-telegram-bot | 21.x | Best Telegram bot library, async support |
| **Automation** | Playwright | 1.40+ | Modern, reliable, better than Selenium for our use case |
| **Database** | PostgreSQL | 15+ | Robust, ACID compliant, excellent for relational data |
| **Cache** | Redis | 7+ | Fast in-memory cache, session storage, task queue |
| **API Framework** | FastAPI | 0.110+ | Modern async API, auto-docs, Pydantic validation |
| **ORM** | SQLAlchemy | 2.0+ | Mature ORM, type hints, async support |
| **Migrations** | Alembic | 1.13+ | Database schema versioning |
| **OCR** | EasyOCR + Tesseract + PassportEye | Latest | Multi-engine fallback for reliability |

#### Infrastructure
| Component | Technology | Rationale |
|-----------|-----------|-----------|
| **Containerization** | Docker | Consistent environments, easy deployment |
| **Orchestration** | Docker Compose | Simple multi-container orchestration |
| **Reverse Proxy** | Nginx | SSL termination, rate limiting |
| **CI/CD** | GitHub Actions | Free, integrated with GitHub |
| **Hosting** | VPS (Ubuntu 22.04) | Cost-effective, full control |
| **Logging** | Loguru | Structured logging, easy setup |

#### External Services
| Service | Purpose | Cost |
|---------|---------|------|
| **2captcha.com** | CAPTCHA solving | ~$3 per 1000 CAPTCHAs |
| **mail.tm** | Temporary email | Free (API) |
| **Telegram Bot API** | Bot platform | Free |
| **Dummy ticket service** | Temporary flight bookings | TBD (integration TODO) |

### 5.3 Component Architecture

#### 5.3.1 Visa Bot Service

**Responsibilities:**
- Handle all Telegram user interactions
- Manage conversation state (ConversationHandler)
- Trigger OCR processing
- Call eVisa API for submissions
- Send notifications
- Manage user data (CRUD)

**Technology:**
- python-telegram-bot (async)
- SQLAlchemy for DB access
- Redis for session storage
- Pydantic for data validation

**Key Modules:**
```
visa-bot/
├── handlers/
│   ├── start.py           # /start, language selection
│   ├── ocr.py             # Passport scanning
│   ├── application.py     # Visa application flow
│   ├── extension.py       # Extension flow
│   ├── batch.py           # Group applications
│   ├── status.py          # Visa status
│   └── data_mgmt.py       # View/delete data
├── services/
│   ├── ocr_service.py     # OCR wrapper (async)
│   ├── evisa_api_client.py # HTTP client for eVisa API
│   ├── notification_service.py
│   └── dummy_ticket_service.py
├── db/
│   ├── models.py          # SQLAlchemy models
│   ├── operations.py      # CRUD operations
│   └── migrations/        # Alembic migrations
├── utils/
│   ├── validators.py      # Input validation
│   ├── formatters.py      # Message formatting
│   └── logger.py          # Logging setup
└── main.py                # Application entry point
```

#### 5.3.2 eVisa API Service

**Responsibilities:**
- Receive visa submission requests via HTTP API
- Automate form filling using Playwright
- Solve CAPTCHAs via 2captcha
- Create temporary emails via mail.tm
- Upload documents to visa website
- Return credentials and payment link

**Technology:**
- FastAPI for HTTP API
- Playwright for browser automation
- 2captcha SDK
- SQLAlchemy for persistence

**Key Modules:**
```
evisa-api/
├── api/
│   ├── routes.py          # FastAPI endpoints
│   └── schemas.py         # Pydantic request/response models
├── parsers/
│   ├── base_parser.py     # Abstract parser with retry logic
│   ├── evisa_parser.py    # Indonesia e-Visa automation
│   └── [future parsers]   # India, Thailand, etc.
├── services/
│   ├── captcha_solver.py  # 2captcha integration
│   ├── email_service.py   # mail.tm integration
│   └── proxy_service.py   # Proxy rotation (optional)
├── db/
│   └── operations.py      # Save submission results
└── main.py
```

**API Endpoints:**
```python
POST /evisa/submit
{
  "full_name": "IVANOV IVAN",
  "passport_number": "123456789",
  # ... all required fields
  "passport_image_base64": "...",
  "profile_image_base64": "...",
  "ticket_pdf_base64": "..."
}

Response:
{
  "status": "success",
  "email": "auto_xyz@mail.tm",
  "password": "SecurePass123",
  "application_id": "IND123456",
  "payment_url": "https://evisa.imigrasi.go.id/payment/xyz"
}
```

#### 5.3.3 Scheduler Service

**Responsibilities:**
- Run periodic tasks (cron jobs)
- Check visas expiring soon (daily at 9 AM)
- Send expiry notifications (15/7/3 days)
- Monitor application status (optional for MVP)

**Technology:**
- APScheduler or simple cron
- SQLAlchemy for DB queries
- Telegram Bot API for sending notifications

**Key Tasks:**
```python
# Daily at 09:00 UTC
async def check_expiring_visas():
    # Find visas expiring in 15, 7, 3 days
    # Send notifications via bot
    pass

# Hourly (optional)
async def monitor_application_status():
    # Check pending applications
    # Update status if approved
    pass
```

### 5.4 Database Schema

**PostgreSQL Schema (Alembic migrations):**

```sql
-- Users table
CREATE TABLE users (
    telegram_id BIGINT PRIMARY KEY,
    username VARCHAR(255),
    language VARCHAR(2) DEFAULT 'ru', -- 'ru' or 'en'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_created_at ON users(created_at);

-- Passport data table
CREATE TABLE passport_data (
    id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(telegram_id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    passport_number VARCHAR(50) NOT NULL,
    birth_date DATE NOT NULL,
    nationality VARCHAR(3) NOT NULL, -- ISO 3166-1 alpha-3
    gender VARCHAR(1) NOT NULL, -- 'M' or 'F'
    passport_expiry DATE NOT NULL,
    passport_photo_file_id VARCHAR(255), -- Telegram file_id
    ocr_confidence DECIMAL(5,2), -- 0.00 - 1.00
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_passport_user ON passport_data(user_id);
CREATE INDEX idx_passport_number ON passport_data(passport_number);

-- Visas table
CREATE TABLE visas (
    id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(telegram_id) ON DELETE CASCADE,
    passport_data_id INTEGER REFERENCES passport_data(id),
    country_code VARCHAR(2) NOT NULL, -- 'ID', 'IN', 'TH', etc.
    visa_type VARCHAR(50) NOT NULL, -- 'e-visa-b211a', 'e-tourist', etc.
    status VARCHAR(20) NOT NULL, -- 'pending', 'active', 'expired', 'rejected'
    application_id VARCHAR(100), -- External visa website ID
    issue_date DATE,
    expiry_date DATE,
    days_remaining INTEGER GENERATED ALWAYS AS (expiry_date - CURRENT_DATE) STORED,

    -- Credentials (encrypted)
    email VARCHAR(255),
    password_encrypted TEXT,

    payment_status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'paid', 'failed'
    payment_link TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_visas_user ON visas(user_id);
CREATE INDEX idx_visas_status ON visas(status);
CREATE INDEX idx_visas_expiry ON visas(expiry_date) WHERE status = 'active';
CREATE INDEX idx_visas_days_remaining ON visas(days_remaining) WHERE status = 'active';

-- Visa extensions table
CREATE TABLE visa_extensions (
    id SERIAL PRIMARY KEY,
    visa_id INTEGER REFERENCES visas(id) ON DELETE CASCADE,
    extension_number INTEGER NOT NULL, -- 1, 2, 3, 4 (max for Indonesia)
    status VARCHAR(20) NOT NULL, -- 'pending', 'approved', 'rejected'
    new_expiry_date DATE,
    ticket_file_id VARCHAR(255), -- Telegram file_id for new ticket
    payment_status VARCHAR(20) DEFAULT 'pending',
    payment_link TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_extension_per_visa UNIQUE(visa_id, extension_number)
);

CREATE INDEX idx_extensions_visa ON visa_extensions(visa_id);
CREATE INDEX idx_extensions_status ON visa_extensions(status);

-- Visa documents table
CREATE TABLE visa_documents (
    id SERIAL PRIMARY KEY,
    visa_id INTEGER REFERENCES visas(id) ON DELETE CASCADE,
    document_type VARCHAR(50) NOT NULL, -- 'photo', 'ticket', 'passport', 'customs'
    file_id VARCHAR(255) NOT NULL, -- Telegram file_id
    file_size INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_documents_visa ON visa_documents(visa_id);

-- Group applications table
CREATE TABLE group_applications (
    id SERIAL PRIMARY KEY,
    group_id UUID NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    created_by_user_id BIGINT REFERENCES users(telegram_id),
    participant_count INTEGER NOT NULL,
    total_cost DECIMAL(10,2),
    payment_status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_groups_creator ON group_applications(created_by_user_id);

-- Group participants table
CREATE TABLE group_participants (
    id SERIAL PRIMARY KEY,
    group_id UUID REFERENCES group_applications(group_id) ON DELETE CASCADE,
    passport_data_id INTEGER REFERENCES passport_data(id),
    visa_id INTEGER REFERENCES visas(id),
    participant_number INTEGER NOT NULL, -- 1, 2, 3, ... order in group

    CONSTRAINT unique_participant_in_group UNIQUE(group_id, participant_number)
);

CREATE INDEX idx_participants_group ON group_participants(group_id);

-- Notifications table (audit trail)
CREATE TABLE notifications (
    id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(telegram_id),
    visa_id INTEGER REFERENCES visas(id),
    notification_type VARCHAR(50) NOT NULL, -- 'expiry_15d', 'expiry_7d', 'expiry_3d'
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    acknowledged BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_notifications_user ON notifications(user_id);
CREATE INDEX idx_notifications_sent ON notifications(sent_at);
```

**Encryption for Sensitive Data:**
```python
# utils/crypto.py
from cryptography.fernet import Fernet
import os

# Key stored in environment variable
ENCRYPTION_KEY = os.getenv("ENCRYPTION_KEY")
cipher = Fernet(ENCRYPTION_KEY)

def encrypt_password(password: str) -> str:
    return cipher.encrypt(password.encode()).decode()

def decrypt_password(encrypted: str) -> str:
    return cipher.decrypt(encrypted.encode()).decode()
```

### 5.5 Data Flow Diagrams

#### 5.5.1 Visa Application Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Visa Bot
    participant R as Redis
    participant DB as PostgreSQL
    participant API as eVisa API
    participant E as evisa.imigrasi.go.id
    participant C as 2captcha
    participant M as mail.tm

    U->>B: /start
    B->>DB: Create/get user
    B->>U: Language & mode selection

    U->>B: Upload passport photo
    B->>B: OCR processing (20s)
    B->>R: Cache OCR result
    B->>DB: Save passport_data
    B->>U: Show extracted data

    U->>B: Confirm data
    U->>B: Select Indonesia
    U->>B: Upload visa photo
    U->>B: Upload ticket
    B->>DB: Save documents (file_ids)

    B->>API: POST /evisa/submit
    Note over API: Start automation
    API->>M: Create temp email
    M-->>API: email@mail.tm
    API->>E: Open visa website
    API->>E: Fill forms
    API->>E: Request CAPTCHA
    E-->>API: CAPTCHA challenge
    API->>C: Solve CAPTCHA
    C-->>API: CAPTCHA solution
    API->>E: Submit CAPTCHA + forms
    API->>E: Upload documents
    E-->>API: Application ID + payment link
    API->>DB: Save credentials
    API-->>B: Response (email, password, link)

    B->>DB: Create visa record (status: pending)
    B->>U: Payment link + credentials
```

#### 5.5.2 Notification Flow

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant DB as PostgreSQL
    participant B as Visa Bot
    participant U as User

    Note over S: Daily cron at 09:00 UTC
    S->>DB: Query visas WHERE days_remaining IN (15, 7, 3)
    DB-->>S: List of expiring visas

    loop For each visa
        S->>DB: Check if notification already sent
        alt Not sent yet
            S->>B: Send notification via Telegram
            B->>U: Push notification
            S->>DB: Log notification sent
        end
    end
```

### 5.6 Key Design Patterns

#### 5.6.1 Retry with Exponential Backoff

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=60)
)
async def submit_visa_with_retry(request):
    """Retry on failure: 4s, 8s, 16s delays"""
    return await evisa_api_client.submit_visa(request)
```

#### 5.6.2 Circuit Breaker

```python
from circuitbreaker import circuit

@circuit(failure_threshold=5, recovery_timeout=60)
async def call_evisa_api(request):
    """
    Stop calling API after 5 consecutive failures.
    Resume after 60 seconds.
    """
    return await evisa_client.submit_visa(request)
```

#### 5.6.3 Graceful Degradation

```python
async def handle_visa_submission(update, context):
    try:
        result = await submit_visa_with_retry(request)
    except CircuitBreakerError:
        # API down - queue for later
        await update.message.reply_text(
            "⚠️ Автоподача временно недоступна.\n"
            "Попробуем снова через 1 час. Уведомим вас."
        )
        await queue_for_retry(user_id, request)
    except Exception as e:
        # Unknown error - offer manual option
        await update.message.reply_text(
            f"❌ Ошибка: {e}\n\n"
            "Вы можете подать заявку вручную:\n"
            "[Открыть сайт](https://evisa.imigrasi.go.id)"
        )
```

### 5.7 Security Considerations

#### 5.7.1 Authentication & Authorization
- **Telegram authentication:** Built-in via Bot API (user IDs verified by Telegram)
- **No passwords:** Users never create passwords in our system
- **Webhook secret:** Telegram webhook protected with secret token

#### 5.7.2 Data Protection
- **Passwords encrypted:** eVisa credentials encrypted in DB (Fernet)
- **Files not stored:** Passport/photo files stored as Telegram file_ids (Telegram handles storage)
- **Logs sanitized:** Never log passwords, passport numbers (masked)
- **HTTPS only:** All external communications over TLS

#### 5.7.3 Input Validation
```python
# All user input validated
from pydantic import BaseModel, Field, validator

class PassportData(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=255, regex="^[A-Z ]+$")
    passport_number: str = Field(..., min_length=6, max_length=20)
    birth_date: date

    @validator('birth_date')
    def validate_age(cls, v):
        if (date.today() - v).days < 18 * 365:
            raise ValueError("Must be 18+ years old")
        return v
```

#### 5.7.4 Rate Limiting
```python
# Redis-based rate limiting
from redis import Redis
from datetime import timedelta

async def check_rate_limit(user_id: int, action: str):
    key = f"rate_limit:{user_id}:{action}"
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, timedelta(minutes=5))

    if count > 10:  # Max 10 actions per 5 minutes
        raise RateLimitError("Too many requests")
```

### 5.8 Performance Optimization

#### 5.8.1 Caching Strategy (Redis)
```python
# OCR results cached for 24h
ocr_result = await redis.get(f"ocr:{file_id}")
if not ocr_result:
    ocr_result = await perform_ocr(file_path)
    await redis.setex(f"ocr:{file_id}", 86400, json.dumps(ocr_result))

# User session data cached
await redis.setex(f"session:{user_id}", 3600, json.dumps(session_data))
```

#### 5.8.2 Database Optimization
- **Indexes:** All foreign keys, frequently queried columns
- **Partitioning:** Not needed for MVP (<100K rows expected)
- **Connection pooling:** SQLAlchemy pool_size=20, max_overflow=10

#### 5.8.3 Async Processing
```python
# OCR runs in thread pool (CPU-bound)
from concurrent.futures import ThreadPoolExecutor
import asyncio

executor = ThreadPoolExecutor(max_workers=4)

async def scan_passport_async(file_path):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, ocr_engine.scan, file_path)
```

### 5.9 Deployment Architecture

#### 5.9.1 Docker Compose Stack

```yaml
# docker-compose.yml
version: '3.8'

services:
  visa-bot:
    build: ./visa-bot
    restart: unless-stopped
    environment:
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
      - DATABASE_URL=postgresql://visa:${DB_PASSWORD}@postgres:5432/visa_db
      - REDIS_URL=redis://redis:6379/0
      - EVISA_API_URL=http://evisa-api:8082
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
    depends_on:
      - postgres
      - redis
      - evisa-api
    ports:
      - "8443:8443"
    volumes:
      - ./logs:/app/logs

  evisa-api:
    build: ./evisa-api
    restart: unless-stopped
    environment:
      - CAPTCHA_KEY=${CAPTCHA_KEY}
      - DATABASE_URL=postgresql://visa:${DB_PASSWORD}@postgres:5432/visa_db
    depends_on:
      - postgres
    ports:
      - "8082:8082"
    volumes:
      - ./logs:/app/logs
    shm_size: '2gb'  # Playwright requirement

  scheduler:
    build: ./scheduler
    restart: unless-stopped
    environment:
      - DATABASE_URL=postgresql://visa:${DB_PASSWORD}@postgres:5432/visa_db
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
    depends_on:
      - postgres
      - redis

  postgres:
    image: postgres:15-alpine
    restart: unless-stopped
    environment:
      - POSTGRES_DB=visa_db
      - POSTGRES_USER=visa
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"

  nginx:
    image: nginx:alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
    depends_on:
      - visa-bot

volumes:
  postgres_data:
  redis_data:
```

#### 5.9.2 CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Install dependencies
        run: pip install -e ".[test]"
      - name: Run tests
        run: pytest tests/ -v --cov

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to VPS
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.VPS_HOST }}
          username: deploy
          key: ${{ secrets.SSH_KEY }}
          script: |
            cd /opt/visa-bot
            git pull
            docker compose pull
            docker compose up -d
            docker compose exec -T visa-bot alembic upgrade head
```

### 5.10 Monitoring & Logging

#### 5.10.1 Structured Logging

```python
from loguru import logger
import sys

# JSON logs for production
logger.add(
    "/var/log/visa-bot/app.json",
    format="{message}",
    serialize=True,
    rotation="100 MB",
    retention="30 days"
)

# Usage
logger.bind(
    user_id=123456,
    action="submit_visa",
    passport_masked="XXX***XXX"
).info("Visa submission started")
```

#### 5.10.2 Health Checks

```python
# FastAPI health endpoint
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow()
    }

@app.get("/health/ready")
async def readiness():
    checks = {
        "database": await check_database(),
        "redis": await check_redis()
    }
    all_healthy = all(c["status"] == "healthy" for c in checks.values())
    return {
        "status": "ready" if all_healthy else "not_ready",
        "checks": checks
    }
```

### 5.11 Existing Code Reuse (60% Ready)

**Components from existing projects:**

| Component | Source | Status | Integration Effort |
|-----------|--------|--------|-------------------|
| **OCR Engine** | Bali_visa | 90% ready | Add async wrapper (1 day) |
| **EvisaParser** | seleniumParser | 95% ready | Wrap in FastAPI endpoint (1 day) |
| **CAPTCHA Solver** | seleniumParser | 100% ready | Direct reuse (0 days) |
| **Mail.tm Client** | seleniumParser | 95% ready | Minor refactoring (0.5 days) |
| **Telegram Handlers** | Bali_visa | 85% ready | Integrate with API (2 days) |
| **BaseParser (Playwright)** | seleniumParser | 95% ready | Direct reuse (0 days) |

**Estimated time saved:** ~7-10 days of development by reusing existing code.

---

## 6. Risks & Mitigation

### 6.1 Technical Risks

#### 6.1.1 Website Changes Break Automation (🔴 High)

**Risk:** evisa.imigrasi.go.id changes form structure, breaking Playwright selectors.

**Probability:** High (government websites update frequently)

**Impact:** Critical (automation stops working, users can't apply)

**Mitigation:**
- ✅ **Monitoring:** Daily health check pings visa website
- ✅ **Alerts:** Telegram notification to team if form structure changed
- ✅ **Fallback:** Manual submission link always provided to users
- ✅ **Flexible selectors:** Use multiple selector strategies (ID, name, XPath)
- ⚠️ **Version control:** Keep screenshots of working forms
- 🔄 **Quick fix SLA:** Fix within 24 hours (prioritize over new features)

**Detection:**
```python
async def check_form_structure():
    """Daily check if visa form structure changed"""
    try:
        page = await browser.new_page()
        await page.goto("https://evisa.imigrasi.go.id")

        # Check critical elements exist
        assert await page.query_selector('input[name="passport_number"]')
        assert await page.query_selector('input[name="full_name"]')
        # ... more checks

        return {"status": "ok"}
    except AssertionError as e:
        # Alert team
        await send_alert_to_team(f"⚠️ Form structure changed: {e}")
        return {"status": "error", "details": str(e)}
```

---

#### 6.1.2 OCR Accuracy Too Low (🟡 Medium)

**Risk:** OCR fails to extract passport data accurately (confidence <85%).

**Probability:** Medium (depends on image quality)

**Impact:** Medium (users frustrated, manual entry required)

**Mitigation:**
- ✅ **Multi-engine fallback:** EasyOCR → Tesseract → PassportEye
- ✅ **Preprocessing:** OpenCV image enhancement (deskew, contrast, denoise)
- ✅ **Manual fallback:** Always allow manual data entry
- ✅ **Feedback loop:** Log failed scans, improve preprocessing
- 🔄 **Research 4th engine:** Explore PaddleOCR or commercial APIs (post-MVP)

**Acceptance:**
- Target: >85% success rate (confidence >0.85)
- Track metric: OCR confidence histogram
- Iterate on preprocessing if <85%

---

#### 6.1.3 CAPTCHA Solving Delays/Failures (🟡 Medium)

**Risk:** 2captcha slow (>60s) or fails frequently.

**Probability:** Medium (depends on service load)

**Impact:** Medium (submission delays, poor UX)

**Mitigation:**
- ✅ **2captcha paid service:** Reliable, 99% uptime
- ✅ **Timeout handling:** Retry after 60s timeout
- ⚠️ **Future:** Evaluate free alternatives (anticaptcha, hcaptcha-solver)
- ✅ **Budget:** Allocated in cost model ($3 per 1000)

**Monitoring:**
```python
captcha_solve_duration = Histogram(
    'captcha_solve_duration_seconds',
    'Time to solve CAPTCHA',
    buckets=[10, 30, 60, 120, 300]
)

captcha_failures_total = Counter(
    'captcha_failures_total',
    'Failed CAPTCHA attempts'
)
```

---

#### 6.1.4 Database Performance Degradation (🟢 Low)

**Risk:** PostgreSQL slows down as data grows.

**Probability:** Low (MVP <10K users)

**Impact:** Low (only affects queries, not core flow)

**Mitigation:**
- ✅ **Indexes:** All FKs and query columns indexed
- ✅ **Connection pooling:** SQLAlchemy pool prevents connection exhaustion
- ✅ **Monitoring:** Log slow queries (>1s)
- 🔄 **Future:** Read replicas, caching layer if needed

---

#### 6.1.5 VPS Resource Exhaustion (🟡 Medium)

**Risk:** Single VPS runs out of CPU/memory during peak load.

**Probability:** Medium (if viral growth)

**Impact:** Medium (bot unresponsive)

**Mitigation:**
- ✅ **Monitoring:** Track CPU/memory usage
- ✅ **Auto-restart:** Docker restart policy: unless-stopped
- ✅ **Vertical scaling:** Easy VPS upgrade (2CPU→4CPU→8CPU)
- ⚠️ **Alert threshold:** >80% CPU for 10 min → alert team
- 🔄 **Horizontal scaling:** Post-MVP (multiple bot replicas)

---

### 6.2 Business Risks

#### 6.2.1 Low User Adoption (🟡 Medium)

**Risk:** Fewer than 200 users in first 8 weeks (kill criteria).

**Probability:** Medium (unproven product-market fit)

**Impact:** High (project failure)

**Mitigation:**
- ✅ **Targeted launch:** Digital nomad communities (Reddit, Facebook, Telegram channels)
- ✅ **Referral incentives:** Future feature for viral growth
- ✅ **Free first visa:** Remove friction for trial
- ✅ **WOW factor:** 20s OCR creates memorable experience
- ⚠️ **Pivot triggers:** <200 users at week 8 → reassess strategy

**Early signals (Week 2):**
- <20 users → change marketing channels
- <50% completion rate → fix onboarding UX
- High bounce at OCR step → improve instructions

---

#### 6.2.2 Inability to Monetize (🟡 Medium)

**Risk:** <10% willingness to pay for 2nd+ service (kill criteria).

**Probability:** Medium (users expect free)

**Impact:** High (no revenue path)

**Mitigation:**
- ✅ **Extension lock-in:** Users MUST extend visa to stay legally (40% extension rate expected)
- ✅ **Dummy tickets:** Clear value ($10 < buying real ticket)
- ✅ **Freemium proven:** First visa free builds trust
- ⚠️ **Pricing research:** A/B test $0 vs $1 for extensions

**Pivot options if monetization fails:**
- B2B model: Sell to visa agencies as white-label
- Ads/sponsorships: Partner with travel services
- Data insights: Aggregate travel trends (anonymized)

---

#### 6.2.3 Legal/Regulatory Issues (🔴 High)

**Risk:** Automation violates visa website ToS or local laws.

**Probability:** Low (already verified not against ToS)

**Impact:** Critical (shutdown)

**Mitigation:**
- ✅ **ToS verified:** Automation not explicitly forbidden
- ✅ **User consent:** Users provide credentials voluntarily
- ✅ **Data compliance:** GDPR-compliant data deletion
- ⚠️ **Legal review:** Consult lawyer if scaling to EU (GDPR) or US (CCPA)
- ✅ **Exit clause:** Can pivot to manual form-filling assistance

**Red flags:**
- Cease & desist letter from visa authority
- Account bans on visa website
- Legal notice

**Response plan:**
- Immediate shutdown if C&D received
- Offer manual submission alternative
- Pivot to educational content (how to apply manually)

---

#### 6.2.4 Competitor Enters Market (🟢 Low)

**Risk:** Established visa agency launches similar bot.

**Probability:** Low (agencies slow to adopt tech)

**Impact:** Medium (market share competition)

**Mitigation:**
- ✅ **First-mover advantage:** Build user base quickly
- ✅ **Superior UX:** 20s OCR, batch mode, proactive notifications
- ✅ **Lock-in:** Saved data makes switching costly
- ✅ **Community:** Word-of-mouth in digital nomad circles
- 🔄 **Differentiation:** Add features competitors can't (AI chat support, travel planning)

---

### 6.3 Operational Risks

#### 6.3.1 Key Person Dependency (🔴 High)

**Risk:** Single developer (you) becomes unavailable.

**Probability:** Low-Medium (illness, burnout)

**Impact:** High (project stalls)

**Mitigation:**
- ✅ **Documentation:** This PRD + code comments
- ✅ **Partner Fedya:** IT manager backup (can maintain infrastructure)
- ✅ **AI-assisted development:** Reduces knowledge barrier for new developers
- ⚠️ **Code simplicity:** Avoid over-engineering
- 🔄 **Hire contractor:** Budget for emergency contractor if needed

---

#### 6.3.2 Third-Party Service Outages (🟡 Medium)

**Risk:** Critical services down (2captcha, mail.tm, Telegram).

**Probability:** Low-Medium (each service has 99%+ uptime)

**Impact:** Medium (temporary service disruption)

**Mitigation:**

| Service | Risk | Mitigation |
|---------|------|------------|
| **Telegram Bot API** | Outage | No mitigation (complete dependency) - accept risk |
| **2captcha** | Slow/down | Retry logic, timeout to manual fallback |
| **mail.tm** | Down | Fallback to user's own email (ask for input) |
| **evisa website** | Down | Graceful degradation, notify user, queue retry |

**Circuit breaker pattern:** Stop calling failing services, resume after recovery timeout.

---

#### 6.3.3 Data Loss (🔴 High)

**Risk:** Database corruption or accidental deletion.

**Probability:** Low (with backups)

**Impact:** Critical (user trust destroyed)

**Mitigation:**
- ✅ **Daily backups:** Automated pg_dump to S3/cloud storage
- ✅ **Retention:** Keep 7 daily + 4 weekly backups
- ✅ **Tested restore:** Verify backups work monthly
- ✅ **Transaction safety:** PostgreSQL ACID guarantees
- ⚠️ **Point-in-time recovery:** WAL archiving (post-MVP)

**Backup script:**
```bash
#!/bin/bash
# Daily backup at 03:00 AM
pg_dump -U visa visa_db | gzip > /backups/visa_db_$(date +%Y%m%d).sql.gz
aws s3 cp /backups/visa_db_$(date +%Y%m%d).sql.gz s3://visa-bot-backups/
# Keep last 7 days
find /backups -name "*.sql.gz" -mtime +7 -delete
```

---

### 6.4 Security Risks

#### 6.4.1 Credential Leakage (🔴 High)

**Risk:** User eVisa credentials (email/password) leaked.

**Probability:** Low (with encryption)

**Impact:** Critical (user accounts compromised)

**Mitigation:**
- ✅ **Encryption at rest:** Fernet encryption for passwords in DB
- ✅ **Encryption key in env:** ENCRYPTION_KEY not in code
- ✅ **No logs:** Passwords never logged (even masked)
- ✅ **TLS in transit:** HTTPS for all external APIs
- ⚠️ **Key rotation:** Rotate encryption key quarterly (post-MVP)

---

#### 6.4.2 SQL Injection / XSS (🟡 Medium)

**Risk:** Malicious input exploits vulnerabilities.

**Probability:** Low (with ORM + validation)

**Impact:** High (data breach)

**Mitigation:**
- ✅ **SQLAlchemy ORM:** Parameterized queries prevent SQL injection
- ✅ **Pydantic validation:** All input validated before DB
- ✅ **No raw SQL:** Avoid raw queries except read-only
- ✅ **Telegram sanitization:** Built-in HTML escaping

---

#### 6.4.3 DDoS / Rate Limiting Bypass (🟢 Low)

**Risk:** Malicious user floods bot with requests.

**Probability:** Low (Telegram has built-in rate limits)

**Impact:** Low (temporary slow-down)

**Mitigation:**
- ✅ **Telegram rate limits:** Built-in (30 msg/sec per user)
- ✅ **Redis rate limiting:** Custom limits (10 OCR/5min per user)
- ✅ **Circuit breaker:** Prevent cascade failures
- 🔄 **IP blocking:** Ban abusive users (post-MVP)

---

### 6.5 Risk Matrix Summary

| Risk | Probability | Impact | Severity | Mitigation Priority |
|------|-------------|--------|----------|---------------------|
| Website changes | High | Critical | 🔴 **P0** | Monitoring + alerts |
| Credential leakage | Low | Critical | 🔴 **P0** | Encryption + audits |
| Data loss | Low | Critical | 🔴 **P0** | Daily backups |
| Legal issues | Low | Critical | 🔴 **P0** | ToS compliance |
| Key person dependency | Medium | High | 🟡 **P1** | Documentation |
| Low adoption | Medium | High | 🟡 **P1** | Marketing + UX |
| Monetization failure | Medium | High | 🟡 **P1** | Pricing research |
| OCR accuracy | Medium | Medium | 🟡 **P2** | Multi-engine |
| CAPTCHA delays | Medium | Medium | 🟡 **P2** | Paid service |
| VPS exhaustion | Medium | Medium | 🟡 **P2** | Monitoring |
| Service outages | Low | Medium | 🟢 **P3** | Fallbacks |
| Database slowdown | Low | Low | 🟢 **P3** | Indexes |
| Competitor | Low | Medium | 🟢 **P3** | UX moat |
| DDoS | Low | Low | 🟢 **P4** | Rate limiting |

---

### 6.6 Contingency Plans

#### If automation breaks (website changes):
1. **Immediate:** Notify users, provide manual link
2. **24h SLA:** Fix selectors, deploy patch
3. **Fallback:** Form-filling guide if fix takes >48h

#### If user growth stalls (<200 users week 8):
1. **Analyze:** Funnel metrics (where users drop off)
2. **Pivot marketing:** Try different channels
3. **UX improvements:** Fix onboarding friction
4. **Kill decision:** Week 12 if still <200 users

#### If monetization fails (<10% willingness to pay):
1. **Pricing experiment:** A/B test $0 vs $0.5 vs $1
2. **Value proposition:** Better communicate benefits
3. **B2B pivot:** Sell to visa agencies
4. **Kill decision:** Month 6 if no revenue path

#### If legal issues arise:
1. **Immediate shutdown** if C&D received
2. **Consult lawyer** within 48h
3. **Pivot to educational** content (guides, tutorials)
4. **Refund users** if services paid

---

### 6.7 Go/No-Go Decision Framework

**Week 8 Checkpoint:**

| Metric | Success | Warning | Failure |
|--------|---------|---------|---------|
| Users | >500 | 200-500 | <200 |
| Completion rate | >80% | 60-80% | <60% |
| Willingness to pay | >25% | 10-25% | <10% |
| Error rate | <5% | 5-10% | >10% |

**Decision:**
- ✅ **All success:** Full speed ahead, plan scaling
- ⚠️ **Any warning:** Investigate, fix root cause, 2-week reassessment
- ❌ **Any failure:** Pivot or kill discussion with partner Fedya

---

## Appendix

### A. Document Versions

**English Version (This Document):**
- Primary reference for development
- Updated: 2026-01-24
- Status: Ready for development

**Russian Version:**
- 🔄 TODO: Translation pending
- Will be linked in table of contents when ready
- For Russian-speaking stakeholders and team members

### B. Change Log

| Date | Version | Changes | Author |
|------|---------|---------|--------|
| 2026-01-24 | 1.0 | Initial PRD created with all sections | PM + Claude |
| | | - Overview and business goals | |
| | | - MVP scope and roadmap (2-4 weeks) | |
| | | - User flows and requirements (29 stories) | |
| | | - Technical architecture (DB schema, stack, patterns) | |
| | | - Risks and mitigation strategies | |

### C. References

**Project Documents:**
- [USER_STORIES.md](./USER_STORIES.md) - Original user stories document (detailed UI mocks)
- [context.txt](./context.txt) - Business and technical context (stakeholder Q&A)
- [TECH_COMPARISON.md](./TECH_COMPARISON.md) - Technical comparison of existing projects
- [DEPLOY_AND_DEVELOPMENT.md](./DEPLOY_AND_DEVELOPMENT.md) - DevOps and CI/CD details
- [MVP_DETAILED_PLAN.md](./MVP_DETAILED_PLAN.md) - Component readiness assessment

**External Resources:**
- [Indonesia e-Visa Portal](https://evisa.imigrasi.go.id) - Target automation website
- [Playwright Documentation](https://playwright.dev/python/) - Browser automation
- [python-telegram-bot](https://docs.python-telegram-bot.org/) - Bot framework
- [2captcha API](https://2captcha.com/api-docs) - CAPTCHA solving service

### D. Glossary

| Term | Definition |
|------|------------|
| **OCR** | Optical Character Recognition - extracting text from images |
| **MRZ** | Machine Readable Zone - bottom lines of passport with encoded data |
| **B211A** | Indonesia e-Visa type for tourism (60 days, extendable 4×30 days) |
| **Dummy ticket** | Temporary flight booking for visa application (not actual travel) |
| **Batch mode** | Group application feature for families/groups (2-10 people) |
| **Circuit breaker** | Design pattern to prevent cascading failures in services |
| **Graceful degradation** | System continues with reduced functionality when components fail |
| **MVP** | Minimum Viable Product - first launchable version with core features |
| **P0/P1/P2** | Priority levels (P0=critical, P1=important, P2=nice to have) |
| **SP** | Story Points - agile estimation unit for development effort |

### E. Approval Signatures

| Role | Name | Signature | Date |
|------|------|-----------|------|
| **Product Manager** | [Your name] | _____________ | _______ |
| **IT Manager** | Федор | _____________ | _______ |
| **Lead Developer** | [Your name / AI-assisted] | _____________ | _______ |

---

### F. Next Steps

**Immediate Actions (Today):**
1. ✅ Review PRD with partner Fedya
2. ⬜ Get approval signatures
3. ⬜ Set up development environment (Docker, PostgreSQL, Redis)
4. ⬜ Initialize Git repository with proper .gitignore
5. ⬜ Create GitHub repository and configure secrets

**Week 1 Kickoff (Tomorrow):**
1. ⬜ Create project board (GitHub Projects or Jira)
2. ⬜ Convert user stories to GitHub Issues
3. ⬜ Set up CI/CD pipeline skeleton
4. ⬜ Database schema implementation + migrations
5. ⬜ Start Phase 1: Foundation development

**Communication:**
- **Daily:** Brief async update in team chat
- **Weekly:** 30-min sync with Fedya on progress
- **Blockers:** Immediate notification if stuck >4 hours

---

**Document Status:** ✅ **READY FOR DEVELOPMENT**

*This PRD is a living document. Updates will be tracked in the Change Log above.*
