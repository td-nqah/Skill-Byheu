---
name: web-design-bh
description: Unified frontend UI engineering, visual design, styling (shadcn/ui + Tailwind CSS), and Web Interface Guidelines audit skill. Use when building or redesigning websites, web apps, or UI components, implementing responsive layouts, theming/dark mode, accessibility (WCAG AA), or auditing/reviewing UI code against best practices.
---

# Web Design-BH (`web-design-bh`)

Production-grade frontend engineering, intentional visual direction, `shadcn/ui` + Tailwind CSS styling, and Vercel Web Interface Guidelines auditing in one unified skill.

---

## 1. Visual Direction & Opening Screen

- **Commit to a tailored aesthetic:** Derive palette, contrast, and rhythm from the subject's real domain—avoid generic AI defaults (purple/indigo gradients everywhere, warm beige+terracotta reflex, `rounded-2xl` on everything, heavy layered shadows, stock 3-column card grids, Lorem ipsum).
- **Color tokens:** Define `:root` CSS variables or Tailwind `@theme` tokens (`bg-surface`, `text-primary`, `text-muted` ≥4.5:1 contrast, 1 deliberate `accent`, semantic status colors only for real state). Set `color-scheme: dark` on `<html>` for dark themes and style native `<select>` explicitly.
- **Opening screen by format:**
  - *Workspaces, dashboards, docs, blogs, news, tools, CVs:* Open **directly into live content**—no `100vh` marketing hero banner.
  - *Landing pages, brands, products, portfolios:* Skip the generic 50/50 split hero. Let `<h1>` + lead visual command full width/depth bleeding to `y = 0` behind a borderless single-line header, paired with ≤25 words of copy, 1 primary CTA, and no bottom 3–4 column KPI/spec strip.
- **Typography discipline:**
  - Max **2 font families** (1 versatile sans or intentional 2-font pairing); use `font-variant-numeric: tabular-nums` instead of adding a 3rd monospace font (unless building a dev/terminal tool).
  - Lock **at most 3 body font-size steps** below the hero (4 only for dense dashboards/tables); keep body prose `<= 65ch`, sentence-case UI labels, no `< 13px` text above the fold, and `text-wrap: balance` on headings.
- **Zero decorative clutter:**
  - Start sections directly with `<h1>`/`<h2>` (no `.eyebrow`/`.kicker` labels, no decorative non-interactive chips/badges/tags, no fake `01`/`02` prefixes or `"LIVE"`/`"SCROLL"` cues).
  - Max 1 primary CTA per section; use segmented controls/tabs/radios/`<select>` for mode/filter choices instead of button walls. Group with whitespace or `1px` dividers, never nested cards-in-cards.
  - Lead headings with user benefits rather than raw specs; avoid em-dashes (`—`) and filler words (*seamless, elevate, reimagined*) in UI copy.

---

## 2. Component Architecture & State

- **Colocate & compose:** Keep component, hook, types, and tests together. Prefer composition (`<Card><CardHeader>...</CardHeader></Card>`) over giant config-prop components. Split components >200 lines and separate data fetching (container: loading/error/empty states) from presentation.
- **State hierarchy (pick simplest):**
  1. `useState` → local UI state
  2. Lifted state → 2–3 sibling components
  3. Context → theme/auth/locale (avoid prop drilling >3 levels)
  4. URL `searchParams` → filters, tabs, pagination, shareable state
  5. React Query / SWR → remote server state with caching & optimistic updates
  6. Zustand / Redux → complex app-wide client state

---

## 3. Styling Stack (`shadcn/ui` + Tailwind CSS)

- **Setup:** `npx shadcn@latest init` and `npx shadcn@latest add <component>` (built on Radix UI primitives + TypeScript). For Vite Tailwind-only: `@tailwindcss/vite` + `@import "tailwindcss";`.
- **Spacing & Responsive:** Mobile-first (`320px`, `768px`, `1024px`, `1440px`), `0.25rem` spacing scale (no arbitrary `13px`), flex/grid over JS layout measurement, `min-w-0` on flex children for `truncate`/`line-clamp-*`, and `env(safe-area-inset-*)` for full-bleed mobile.
- **Forms:** Use `react-hook-form` + `zod` (`@hookform/resolvers/zod`), explicit `<label htmlFor>`, correct `type`/`inputmode`/`autocomplete`, inline errors, never block paste (`onPaste` + `preventDefault`), and `spellCheck={false}` on emails/codes/usernames.
- **Motion:** Brisk `140ms–240ms` `cubic-bezier(0.22, 1, 0.36, 1)`. Animate `transform`/`opacity`/`clip-path` only; **never `transition: all`**; always honor `@media (prefers-reduced-motion: reduce)`.

---

## 4. UI Review & Audit Checklist (Web Interface Guidelines)

Use this checklist before shipping or when asked to *"review my UI"*, *"audit design"*, or *"check accessibility"*. Output findings in terse `file:line` format.

- **Accessibility & Focus:**
  - Semantic HTML first (`<button>` for actions, `<a>`/`<Link>` for navigation—never `<div onClick>`).
  - Icon-only buttons need `aria-label`; decorative icons `aria-hidden="true"`; images `alt` + explicit `width`/`height`; async toasts/errors `aria-live="polite"`.
  - Visible `focus-visible:ring-*` (never `outline-none` without replacement); trap/restore focus in dialogs; sticky headers must not cover focused elements.
- **States & Content:**
  - Handle loading (skeletons, `"Loading…"` with `…`), empty, error (with next-step fix), and permission states.
  - Use `Intl.DateTimeFormat` / `Intl.NumberFormat` (no hardcoded formats); `translate="no"` on brand names/code tokens; guard SSR hydration mismatches on dates/inputs.
- **Performance & Touch:**
  - Virtualize lists >50 items (`content-visibility: auto` or `virtua`); no layout reads (`getBoundingClientRect`, `offsetHeight`) during render; `loading="lazy"` below fold, `priority` above fold.
  - `touch-action: manipulation`, `overscroll-behavior: contain` in modals/drawers, destructive actions require confirmation or undo.
- **Flag these Anti-Patterns immediately:**
  - `user-scalable=no` or `maximum-scale=1`
  - `transition: all` / `transition-all`
  - `outline-none` without `focus-visible` replacement
  - `<div>`/`<span>` with `onClick` instead of `<button>` or `<a>`
  - Images without dimensions, inputs without labels, icon buttons without `aria-label`
  - Layout verified across desktop (above + below fold) and mobile (`390x844`) with zero horizontal overflow.

---

## 5. Reference Sources & Auto-Update Protocol

This skill consolidates and synthesizes best practices from:
1. **vercel-labs/web-interface-guidelines** (`https://github.com/vercel-labs/web-interface-guidelines`) — Web Interface Guidelines review checklist & anti-patterns.
2. **frontend-ui-engineering** — Component architecture, state hierarchy, WCAG AA accessibility, production UI patterns.
3. **gemini-frontend-design** (Google Gemini) — Tailored visual direction, 3-size typography discipline, hero/format matching, calibrated motion.
4. **ui-styling** (claudekit) — `shadcn/ui`, Tailwind CSS `@theme`, `react-hook-form` + `zod` patterns.
5. **Skill-Byheu (Master Repo)** (`https://github.com/td-nqah/Skill-Byheu/tree/main/WebDesign-ByHeu`) — Canonical distribution of `web-design-bh`.

### When the user asks *"có bản cập nhật chưa"* or *"update skill web-design-bh"*:
1. Use `search_web` to check latest commits/releases on `vercel-labs/web-interface-guidelines`, `ui.shadcn.com`, and `td-nqah/Skill-Byheu`.
2. Compare new rules, component patterns, or audit checks against this `SKILL.md`.
3. Summarize changes and update `web-design-bh/SKILL.md` locally + push to `td-nqah/Skill-Byheu` (`WebDesign-ByHeu/SKILL.md`) if requested.
