---
name: diagram-bh
description: Unified technical diagramming skill (UML 2.5, ERD 3NF, system architecture, C4, BPMN, flowcharts, wireframes, and 50+ data/process visuals) optimized for Vietnamese reports and technical documentation (báo cáo đồ án, phân tích thiết kế hệ thống OOAD). Auto-routes between self-contained HTML + Inline SVG, draw.io XML (.drawio), and Mermaid. Triggers on requests to draw/design/convert diagrams, UML, ERD, sequence, class, use case, robustness BCE, activity swimlanes, architecture, or .drawio files (vẽ sơ đồ, thiết kế hệ thống).
---

# Diagram-BH (`diagram-bh`)

Unified diagramming skill combining editorial HTML+SVG precision, draw.io mxGraph XML authoring, formal UML 2.5 / C4 / ERD standards, and Mermaid workflows.

> **MANDATORY OUTPUT LANGUAGE RULE:**
> Although these instructions are in English to minimize input tokens, **ALL generated diagram content** (titles, node labels, edge labels, legends, annotations, summaries, and explanations) **MUST be in Vietnamese** (tiếng Việt có dấu đầy đủ, chuẩn ngữ pháp), unless the user explicitly requests English. Keep standard technical tokens (`PK`, `FK`, `unique`, `NOT NULL`, `alt`, `opt`, `loop`, `<<boundary>>`, `<<control>>`, `<<entity>>`, HTTP methods, SQL types) as-is.

---

## 1. Format Routing Table

Select the optimal output format before drawing:

| Diagram Type | Recommended Format | Rationale & Standard |
|---|---|---|
| **Biểu đồ lớp miền & chi tiết** (Domain/Detailed Class), **ERD** (Chuẩn CSDL 3NF), **Sequence**, **State Machine**, **Architecture** (3-tier, C4, Deployment, Delta), **Data Flow**, **Screen Flow**, **Sankey / Gantt / Quadrant / Timeline / Wardley / Story Map** | **HTML + Inline SVG** *(default, editorial style)* | Absolute coordinate control, zero Vietnamese diacritic clipping/overlap when printing to Word/PDF, consistent typography and semantic palette. |
| **Use Case Diagram** (*Actor người que*), **Actor Generalization**, **Robustness (BCE)**, **Activity Diagram (Swimlanes / Làn bơi)**, **Network Topology**, **BPMN** | **draw.io XML (`.drawio`)** *(or UML-standard SVG)* | Native UML 2.5 shapes (stick-figure Actor, `<<boundary>>`, `<<control>>`, `<<entity>>`, swimlanes) and drag-and-drop editing in VS Code (`hediet.vscode-drawio`) or draw.io. |
| **Quick text-first / Git-diffable diagrams** (Sequence, Class, State, ERD, Git Graph) | **Mermaid** *(with custom theme)* | Lightweight, easy Git diff, ideal for rapid variants from text specs. |
| **Interactive Web Explorers** | **HTML+SVG Explore** / **React Flow** / **Cytoscape.js** | Use ELK/Dagre for auto-layout on dense graphs; provide search, filter, pan/zoom, and keyboard access. |

---

## 2. HTML + Inline SVG Design System (Anti-"Mermaid Slop")

### Philosophy & Complexity Budget
- **Target density: 4/10.** Every node must represent a distinct idea; if a 3-column table communicates better, use a table.
- **Per-diagram budget:** Max **9 nodes**, **12 arrows**, **2 focal (`accent`) elements**, **2 annotation callouts**. If exceeded, split into Overview + Detail (exception: `faithful` import mode allows up to 24 zoned nodes).
- **4px Grid & Vietnamese Safe Margins:** Node origins, widths, heights, gaps, and padding must be divisible by 4. Always add **16–24px padding** and extra `viewBox` margin so Vietnamese diacritics (*dấu tiếng Việt*: `ă`, `â`, `đ`, `ê`, `ô`, `ơ`, `ư`, tone marks) never clip or touch borders.

### Typography & Palette
- **Fonts (Vietnamese-safe):**
  - Editorial/UI: `Inter`, `Segoe UI`, `Roboto` (sans-serif) for node names; `Geist Mono` / `Consolas` ONLY for ports, URLs, SQL types, commands (never blanket mono).
  - Academic/Report (*Báo cáo đồ án / tài liệu Word*): `Times New Roman`, high-contrast black/dark-gray on white (`#FFFFFF` / `#F5F5F5`).
- **Styling rules:** No heavy drop shadows (`box-shadow` out, 1px hairline borders in). Max `rx=6` (`6–10px` radius, never `rounded-2xl` pills).
- **Semantic roles:** `paper` (page bg), `ink` (primary text/stroke), `muted`/`soft` (secondary text/default arrows), `rule` (hairline borders), `accent` (1–2 focal elements max), `link` (HTTP/API/external calls).

### 6 Mandatory Connector Rules (Zero-Tolerance)
1. **Orthogonal only:** Use rounded right-angle elbows (`r=8`, min `r=6`); straight `<line>` only when sharing x or y. No diagonal slants.
2. **Label gap:** Every arrow label sits on an opaque `fill="{paper}"` mask `<rect>` with a 6–10px visible gap from its stroke; never use vertical `writing-mode` text.
3. **No overlaps:** Offset parallel routes by ≥12px; use a bridge/hop at crossings.
4. **Fan attach points:** Distribute connectors on one box edge at `L * k / (N + 1)`, ≥12px apart.
5. **No transit behind non-endpoint boxes:** Reroute around boxes. If geometrically unavoidable: dashed stroke (`4,3`), label at visible end, no marker on intervening box.
6. **Draw order & Accessible SVG:** Draw arrows *before* boxes so lines sit behind nodes. Root `<svg>` must carry `role="img"`, `aria-labelledby="<slug>-title <slug>-desc"`, with `<title>` as first child before `<defs>`. Wrap in `overflow-x: auto` with `min-width` equal to `viewBox` width.

### Output Structure
- Produce a **single self-contained `.html` file** (embedded CSS, inline SVG, no external images). Static by default; if motion is requested, respect `prefers-reduced-motion: reduce`.

---

## 3. UML 2.5, Database & OOAD Standards (Chuẩn báo cáo tiếng Việt)

- **Class Diagram (*Biểu đồ lớp miền & chi tiết*):**
  - Include visibility (`+` public, `-` private, `#` protected), data types, and multiplicity (*bản số*: `1`, `0..1`, `0..*`, `1..*`).
  - Relationship arrows: Inheritance (`endArrow=block;endFill=0`), Realization (`dashed=1;endArrow=block;endFill=0`), Composition (`startArrow=diamond;startFill=1`), Aggregation (`startArrow=diamond;startFill=0`), Dependency (`dashed=1;endArrow=open`), Association (`endArrow=open`).
- **ERD / Database Schema (*Chuẩn CSDL 3NF*):**
  - Clearly mark `PK`, `FK`, `unique`, `NOT NULL`, SQL types, and Crow's Foot cardinality (`ERone`, `ERmany`, `ERmandOne`, `ERzeroToOne`).
  - Route foreign keys in dedicated gutters/ports; never run connectors underneath table boxes or column text.
- **Sequence Diagram:**
  - Solid arrow (`endArrow=block;endFill=1`) for synchronous calls; dashed open arrow (`dashed=1;endArrow=open;endFill=0`) for returns.
  - Use UML combined fragments (*Khung kết hợp*): `alt`, `opt`, `loop`.
- **Robustness Diagram (BCE):**
  - Strict connection rules: **Actor** connects ONLY to **Boundary** (`<<boundary>>`); **Boundary** connects ONLY to **Actor** and **Control** (`<<control>>`); **Entity** (`<<entity>>`) connects ONLY to **Control**.
- **Source Fidelity:** When visualizing existing code/schemas, preserve source IDs/names and explicitly flag inferred relationships.

---

## 4. draw.io XML (`.drawio`) Authoring Spec

### Minimal Valid Skeleton
```xml
<mxfile host="Electron" modified="" version="26.0.0">
  <diagram id="page-1" name="Page-1">
    <mxGraphModel dx="1422" dy="762" grid="1" gridSize="10" guides="1"
                  tooltips="1" connect="1" arrows="1" fold="1"
                  page="1" pageScale="1" pageWidth="1169" pageHeight="827"
                  math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- Cells go here -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

### Critical Rules
- `id="0"` and `id="1"` are **mandatory** first cells; all cell `id`s must be globally unique per `<diagram>` page.
- Align shapes to **10px grid** (standard box `120x60`, swimlane `160x80`+, A4 landscape `1169x827`).
- Children inside a swimlane/container (`parent="tier1"`) use coordinates **relative** to that container; cross-tier connectors use `parent="1"`.
- Always set `whiteSpace=wrap;html=1;` on vertices; escape XML chars (`&` -> `&amp;`, `<` -> `&lt;`, `>` -> `&gt;`).
- **Sequence lifelines:** Use floating edges (`edge="1" parent="1"`) with `<mxPoint as="sourcePoint" />` and `<mxPoint as="targetPoint" />` inside `<mxGeometry>` instead of `source`/`target`.
- **Semantic Palette:** Primary `#dae8fc`/`#6c8ebf`, Success `#d5e8d4`/`#82b366`, Warning `#fff2cc`/`#d6b656`, Error `#f8cecc`/`#b85450`, Neutral `#f5f5f5`/`#666666`, External `#e1d5e7`/`#9673a6`.

---

## 5. Execution & Pre-Output Gate

1. **Clarify & Route:** Identify diagram type, audience, and format (default: HTML + Inline SVG).
2. **Plan Layout:** Organize into tiers/rows, enforce complexity budget and grid alignment.
3. **Generate:** Emit complete, self-contained HTML+SVG, `.drawio` XML, or Mermaid code with **Vietnamese labels**.
4. **Pre-Output Verification:**
   - [ ] All labels, titles, and explanations are in **Vietnamese** without spelling errors or clipped diacritics.
   - [ ] Zero overlapping boxes, zero connector-through-box crossings, all arrow labels masked.
   - [ ] UML 2.5 / ERD / BCE rules satisfied (visibility, types, `PK`/`FK`, multiplicity, BCE constraints).
   - [ ] `.drawio` XML is well-formed (`id="0"`, `id="1"`, valid `source`/`target`/`parent` refs).

---

## 6. Reference Sources & Auto-Update Protocol

This skill consolidates and synthesizes best practices from the following upstream sources:
1. **diagram-design** (`https://github.com/cathrynlavery/diagram-design`) — Editorial HTML + Inline SVG design system, 54 visual types, 6 connector rules, complexity budget, import/export workflows.
2. **drawio-skill & draw-io-diagram-generator** (`https://github.com/Agents365-ai/drawio-skill`) — `.drawio` mxGraph XML authoring, UML 2.5 & ER shapes, swimlanes, validation rules.
3. **pretty-mermaid-skills** (`https://github.com/imxv/pretty-mermaid-skills`) — Mermaid themes and local SVG/PNG rendering.
4. **uml-and-software-architecture-visualization** — Formal UML 2.5, C4, BPMN, DBML, Structurizr, XMI/UMLDI, and interactive architecture explorer patterns.
5. **Skill-Byheu (Master Repo)** (`https://github.com/td-nqah/Skill-Byheu/tree/main/Diagram-ByHeu`) — Canonical Vietnamese-adapted distribution of `diagram-bh`.

### When the user asks *"có bản cập nhật chưa"* or *"update skill diagram-bh"*:
1. Use `search_web` to check the latest commits/releases across the upstream repositories above (and `td-nqah/Skill-Byheu`).
2. Compare new diagram types, layout rules, XML recipes, or themes against this `SKILL.md`.
3. Summarize the new improvements in **Vietnamese** for the user, update `diagram-bh/SKILL.md` locally, and push to `td-nqah/Skill-Byheu` (`Diagram-ByHeu/SKILL.md`) if requested.
