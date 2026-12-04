# Sacco Digital Savings Tracker — User & Treasurer Manual

**System:** Sacco Digital Savings Tracker (`SWE3020B`)  
**Audience:** SACCO Members, Peer Guarantors, Treasurers, and System Administrators  
**API Base Path:** `/api/v1` (Interactive API docs available at `/docs`)  

---

## 1. System Overview & User Roles

The Sacco Digital Savings Tracker helps cooperative members save money, buy equity shares, request loans, and track every shilling on an immutable double-entry ledger.

The platform enforces three role levels (`UserRole`):
- **Member (`member`):** Can register, view their savings balance, make deposits, apply for loans, accept or decline guarantor requests, and view their own ledger history.
- **Treasurer (`treasurer`):** Can do everything a Member can do, plus review eligible loan applications, approve or reject loans, disburse funds, and view SACCO-wide audit records.
- **Administrator (`admin`):** Can manage member accounts, view full forensic audit logs (`/api/v1/audit/logs`), and oversee system health.

---

## 2. Getting Started: Registration & Login

### 2.1 Creating a Member Account
Send a `POST` request to `/api/v1/auth/register` with your email, full name, phone number, and password.
1. Your phone number and email must be unique.
2. Passwords are hashed before storage. Plaintext passwords are never saved.
3. Registration creates an empty `SavingsAccount` with `0.00` savings and `0.00` shares.

### 2.2 Signing In
Send your credentials to `/api/v1/auth/login` to receive a signed JWT bearer token.
- Include the header `Authorization: Bearer <token>` on every protected request or sign in through the React frontend login page.
- Tokens expire automatically for security. Sign in again if the API returns `401 Unauthorized`.

---

## 3. Managing Savings & Shares

In this SACCO, confirmed deposits increase both your total savings balance and your equity share capital (`total_shares`).

### 3.1 Making a Deposit (M-Pesa or Bank)
1. Open the **Deposits** tab in the dashboard or call `POST /api/v1/savings/deposit`.
2. Enter a positive monetary amount (`amount > 0`), select a payment channel (`mpesa` or `bank`), and supply your registered phone number.
3. The payment gateway issues a unique external receipt reference (`reference_code`).
4. The ledger service records an append-only `DEPOSIT` entry and logs the change in the audit trail.

### 3.2 Checking Balances & Transaction Statements
- Call `GET /api/v1/savings/account` to view your current `total_savings`, `total_shares`, and last update timestamp.
- Call `GET /api/v1/savings/transactions` to download your chronological ledger entries showing `transaction_type`, `amount`, `balance_after`, and `reference_code`.

---

## 4. Loans & Peer Guarantors

SACCO bylaws enforce two safety checks before any loan can advance:
1. **Borrowing Limit:** Your requested principal cannot exceed `3.0x` your accumulated shares (`MAX_LOAN_SAVINGS_MULTIPLIER`).
2. **Co-Guarantor Rule:** At least **two peer members** must accept guarantor pledges covering the loan, and a borrower cannot guarantee their own loan.

### 4.1 Applying for a Loan
1. Open the **Loans** page or call `POST /api/v1/loans/apply`.
2. Provide `principal_amount`, `duration_months`, and the list of proposed guarantor member IDs.
3. A submitted loan starts in the `PENDING` state while peer guarantors respond.

### 4.2 Responding as a Guarantor
- Proposed guarantors review pending pledges and call `POST /api/v1/loans/guarantor/{commitment_id}/respond` with `ACCEPTED` or `DECLINED`.
- Once at least two guarantors accept, the application becomes ready for Treasurer review.

### 4.3 Repaying a Loan
- Borrowers call `POST /api/v1/loans/{loan_id}/repay` with a positive fixed-point repayment amount.
- Each repayment reduces `balance_outstanding` and records a `LOAN_REPAYMENT` ledger entry. When the balance reaches `0.00`, the loan status moves to `CLOSED`.

---

## 5. Treasurer & Admin Operations

Only authenticated users with `treasurer` or `admin` roles can execute oversight routes:
- **Approve or Reject Loans:** Call `POST /api/v1/loans/{loan_id}/review` after confirming that share multipliers and guarantor commitments are satisfied.
- **Disburse Approved Loans:** Call `POST /api/v1/loans/{loan_id}/disburse` to credit the borrower and log a `LOAN_DISBURSEMENT` transaction.
- **Inspect Audit Logs:** Call `GET /api/v1/audit/logs` (`admin` / `treasurer`) to review actor emails, actions, entity IDs, and balance deltas across every financial mutation.

---

## 6. Troubleshooting & Common Error Codes

| HTTP Status | Likely Cause | User Action |
|:---:|---|---|
| **400 Bad Request** | Negative deposit, loan above `3x` share cap, or self-guarantee attempt | Check amount bounds (`> 0`), share cap, and select two distinct peer guarantors. |
| **401 Unauthorized** | Missing or expired JWT bearer token | Sign in again via `/api/v1/auth/login` to refresh your token. |
| **403 Forbidden** | Member attempted a Treasurer or Admin action | Ask an authorized Treasurer or Administrator to run the approval step. |
| **404 Not Found** | Unknown member ID, savings account, or loan ID | Confirm the numeric ID in your dashboard or account list before retrying. |
| **409 Conflict** | Duplicate M-Pesa/Bank payment receipt reference | Check `/api/v1/savings/transactions` — your deposit was already posted safely without double-crediting. |
