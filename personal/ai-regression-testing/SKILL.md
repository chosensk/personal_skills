---
name: ai-regression-testing
description: Regression testing strategies for AI-assisted development. Sandbox-mode API testing without database dependencies, automated bug-check workflows, and patterns to catch AI blind spots where the same model writes and reviews code.
metadata:
  origin: ECC
---

# AI Regression Testing

Testing patterns for AI-assisted development. A shared assumption can affect implementation and review; independently derived expected outcomes and appropriate tests reduce that risk. Project rules, authorized scope, and formal review policy remain authoritative.

## When to Activate

- AI agent (Codex or Cursor) has modified API routes or backend logic
- A bug was found and fixed — need to prevent re-introduction
- Project has a sandbox/mock mode that can be leveraged for DB-free testing
- Running `/bug-check` or similar review commands after code changes
- Multiple code paths exist (sandbox vs production, feature flags, etc.)

## The Core Problem

When an AI writes code and then reviews its own work, it carries the same assumptions into both steps. This creates a predictable failure pattern:

```
AI writes fix → AI reviews fix → AI says "looks correct" → Bug still exists
```

**Real-world example** (observed in production):

```
Fix 1: Added notification_settings to API response
  → Forgot to add it to the SELECT query
  → AI reviewed and missed it (same blind spot)

Fix 2: Added it to SELECT query
  → TypeScript build error (column not in generated types)
  → AI reviewed Fix 1 but didn't catch the SELECT issue

Fix 3: Changed to SELECT *
  → Fixed the production path, while the sandbox response still omitted the field
  → Review did not compare the response shapes across both paths

Fix 4: A regression test caught the sandbox mismatch on its first run:
```

This example illustrates a sandbox/production path mismatch caught by a regression test after several fix attempts. It does not establish a general frequency ranking.

## Sandbox-Mode API Testing

If the project already has a suitable sandbox/mock mode, it can provide fast feedback. A mock does not by itself establish production, database, or integration behavior. Follow the project test configuration and do not add infrastructure solely for this example.

### Setup (Vitest + Next.js App Router)

```typescript
// vitest.config.ts
import { defineConfig } from "vitest/config";
import path from "path";

export default defineConfig({
  test: {
    environment: "node",
    globals: true,
    include: ["__tests__/**/*.test.ts"],
    setupFiles: ["__tests__/setup.ts"],
  },
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "."),
    },
  },
});
```

```typescript
// __tests__/setup.ts
// Force sandbox mode — no database needed
process.env.SANDBOX_MODE = "true";
process.env.NEXT_PUBLIC_SUPABASE_URL = "";
process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY = "";
```

### Test Helper for Next.js API Routes

```typescript
// __tests__/helpers.ts
import { NextRequest } from "next/server";

export function createTestRequest(
  url: string,
  options?: {
    method?: string;
    body?: Record<string, unknown>;
    headers?: Record<string, string>;
    sandboxUserId?: string;
  },
): NextRequest {
  const { method = "GET", body, headers = {}, sandboxUserId } = options || {};
  const fullUrl = url.startsWith("http") ? url : `http://localhost:3000${url}`;
  const reqHeaders: Record<string, string> = { ...headers };

  if (sandboxUserId) {
    reqHeaders["x-sandbox-user-id"] = sandboxUserId;
  }

  const init: { method: string; headers: Record<string, string>; body?: string } = {
    method,
    headers: reqHeaders,
  };

  if (body) {
    init.body = JSON.stringify(body);
    reqHeaders["content-type"] = "application/json";
  }

  return new NextRequest(fullUrl, init);
}

export async function parseResponse(response: Response) {
  const json = await response.json();
  return { status: response.status, json };
}
```

### Writing Regression Tests

Add focused regression tests for identified bugs when feasible, and test new or changed behavior according to acceptance, risk, and project rules.

```typescript
// __tests__/api/user/profile.test.ts
import { describe, it, expect } from "vitest";
import { createTestRequest, parseResponse } from "../../helpers";
import { GET, PATCH } from "@/app/api/user/profile/route";

// Define the contract — what fields MUST be in the response
const REQUIRED_FIELDS = [
  "id",
  "email",
  "full_name",
  "phone",
  "role",
  "created_at",
  "avatar_url",
  "notification_settings",  // ← Added after bug found it missing
];

describe("GET /api/user/profile", () => {
  it("returns all required fields", async () => {
    const req = createTestRequest("/api/user/profile");
    const res = await GET(req);
    const { status, json } = await parseResponse(res);

    expect(status).toBe(200);
    for (const field of REQUIRED_FIELDS) {
      expect(json.data).toHaveProperty(field);
    }
  });

  // Regression test for the missing-field bug described above
  it("notification_settings follows its nullable contract (BUG-R1 regression)", async () => {
    const req = createTestRequest("/api/user/profile");
    const res = await GET(req);
    const { json } = await parseResponse(res);

    expect("notification_settings" in json.data).toBe(true);
    const ns = json.data.notification_settings;
    expect(ns === null || typeof ns === "object").toBe(true);
    if (ns !== null) {
      expect(ns).toEqual({ email: expect.any(Boolean), push: expect.any(Boolean) });
    }
  });
});
```

### Testing a Sandbox Response Against Its Contract

One possible regression is fixing a production path while forgetting a sandbox path, or vice versa.

```typescript
// Test that sandbox responses match the expected contract
describe("GET /api/user/messages (conversation list)", () => {
  it("includes partner_name in sandbox mode", async () => {
    const req = createTestRequest("/api/user/messages", {
      sandboxUserId: "user-001",
    });
    const res = await GET(req);
    const { json } = await parseResponse(res);

    // This caught a bug where partner_name was added
    // to production path but not sandbox path
    expect(json.data.length).toBeGreaterThan(0); // Arrange a nonempty fixture.
    for (const conv of json.data) {
      expect("partner_name" in conv).toBe(true);
    }
  });
});
```

## Integrating Tests into Bug-Check Workflow

The following is a project-specific illustration, not a mandatory command,
ordering, review dispatcher, or permission to change project configuration. Use
the actual project gates and the controlling formal-review toolchain.

### Example Custom Command Definition

```markdown
<!-- .Codex/commands/bug-check.md -->
# Bug Check

## Step 1: Example project checks

When configured and applicable, run project-selected checks:

    npm run test       # Vitest test suite
    npm run build      # TypeScript type check + build

- Report test and build failures with their actual cause and impact
- Report failed or blocked required checks; follow the project review policy

## Step 2: Code Review (AI review)

1. Sandbox / production path consistency
2. API response shape matches frontend expectations
3. SELECT clause completeness
4. Error handling with rollback
5. Optimistic update race conditions

## Step 3: For each bug fixed, propose a regression test
```

### The Workflow

```
User: "バグチェックして" (or "/bug-check")
  │
  ├─ Step 1: npm run test
  │   ├─ FAIL → Bug found mechanically (no AI judgment needed)
  │   └─ PASS → Continue
  │
  ├─ Step 2: npm run build
  │   ├─ FAIL → Type error found mechanically
  │   └─ PASS → Continue
  │
  ├─ Step 3: AI code review (with known blind spots in mind)
  │   └─ Findings reported
  │
  └─ Step 4: For each fix, write a regression test
      └─ Next bug-check catches if fix breaks
```

## Common AI Regression Patterns

### Pattern 1: Sandbox/Production Path Mismatch

This pattern appeared in the example above. The fix attempts are one incident, not independent regression samples.

```typescript
// FAIL: AI adds field to production path only
if (isSandboxMode()) {
  return { data: { id, email, name } };  // Missing new field
}
// Production path
return { data: { id, email, name, notification_settings } };

// PASS: Both paths must return the same shape
if (isSandboxMode()) {
  return { data: { id, email, name, notification_settings: null } };
}
return { data: { id, email, name, notification_settings } };
```

**Test to catch it**:

```typescript
it("sandbox response includes the independently required fields", async () => {
  // In test env, sandbox mode is forced ON
  const res = await GET(createTestRequest("/api/user/profile"));
  const { json } = await parseResponse(res);

  for (const field of REQUIRED_FIELDS) {
    expect(json.data).toHaveProperty(field);
  }
});
```

### Pattern 2: SELECT Clause Omission

**Applicability**: relevant where an explicit SELECT list is used.

```typescript
// FAIL: New column added to response but not to SELECT
const { data } = await supabase
  .from("users")
  .select("id, email, name")  // notification_settings not here
  .single();

return { data: { ...data, notification_settings: data.notification_settings } };
// → notification_settings is always undefined

// PASS: Explicitly include the authorized fields required by the contract
const { data } = await supabase
  .from("users")
  .select("id, email, name, notification_settings")
  .single();
```

### Pattern 3: Error State Leakage

**Applicability**: relevant when errors and previously loaded state coexist.

```typescript
// FAIL: Error state set but old data not cleared
catch (err) {
  setError("Failed to load");
  // reservations still shows data from previous tab!
}

// PASS: Clear related state on error
catch (err) {
  setReservations([]);  // Clear stale data
  setError("Failed to load");
}
```

### Pattern 4: Optimistic Update Without Proper Rollback

```typescript
// FAIL: No rollback on failure
const handleRemove = async (id: string) => {
  setItems(prev => prev.filter(i => i.id !== id));
  await fetch(`/api/items/${id}`, { method: "DELETE" });
  // If API fails, item is gone from UI but still in DB
};

// PASS: Reconcile from the server after failure so concurrent successes remain removed
const handleRemove = async (id: string) => {
  setItems(prev => prev.filter(i => i.id !== id));
  try {
    const res = await fetch(`/api/items/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error("API error");
  } catch (deleteError) {
    try {
      const res = await fetch("/api/items");
      if (!res.ok) throw new Error("List request failed");
      setItems(await res.json());
      setError("Delete failed; the list was refreshed from the server");
      reportErrors({ deleteError });
    } catch (reconcileError) {
      setError("Delete failed and the current list could not be confirmed");
      reportErrors({ deleteError, reconcileError });
    }
  }
};
```

Here, `setError` updates the page's visible error state and `reportErrors`
stands for the project's error-reporting mechanism. Replace both with the
application's actual interfaces.

When reconciling by request, ensure the collection response is parsed into the
same item shape expected by the UI. If both the mutation and reconciliation
fail, retain the failure state and report it as unresolved. If the product
contract requires an immediate optimistic rollback, restore only the failed
item against current state rather than replacing the entire collection with a
stale snapshot.

## Strategy: Test Where Bugs Were Found

When a UI regression depends on browser layout, settings surviving a refresh, or keyboard focus, reproduce it on the actual page in a browser. Record what the component test asserted and what the browser run observed separately. If the page could not be exercised, mark that behavior unverified. For list and grid interactions, use `browser-grid-acceptance` when available.

Don't aim for 100% coverage. Instead:

```
Bug found in /api/user/profile     → Write test for profile API
Bug found in /api/user/messages    → Write test for messages API
Bug found in /api/user/favorites   → Write test for favorites API
New high-risk behavior              → Add acceptance-based tests as warranted
```

**Why this works with AI development:**

1. AI tends to make the **same category of mistake** repeatedly
2. Bugs cluster in complex areas (auth, multi-path logic, state management)
3. A meaningful test catches the regression only within its exercised inputs and boundary
4. Prioritize tests by observable behavior, project requirements and risk

## Quick Reference

| AI Regression Pattern | Test Strategy | Priority |
|---|---|---|
| Sandbox/production mismatch | Check each applicable path against independently defined contract | High |
| SELECT clause omission | Assert all required fields in response |  High |
| Error state leakage | Assert state cleanup on error |  Medium |
| Missing rollback | Assert state restored on API failure |  Medium |
| Type cast masking null | Assert presence separately, then validate nullability and value shape against the contract | Medium |

## DO / DON'T

**DO:**
- For an authorized fix, add a meaningful regression test where feasible (before fixing it if practical)
- Test the API response shape, not the implementation
- Run appropriate project checks in the order required by the actual task and policy
- Keep tests appropriately fast without replacing necessary integration checks
- Name tests after the bug they prevent (e.g., "BUG-R1 regression")

**DON'T:**
- Omit acceptance-based tests for new or changed high-risk behavior solely because no bug has been observed
- Trust AI self-review as a substitute for automated tests
- Assume a sandbox-only test proves production behavior
- Write integration tests when unit tests suffice
- Treat an aspirational percentage as a configured gate, or ignore a project-mandated coverage threshold
