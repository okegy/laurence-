# UI Components Library

<cite>
**Referenced Files in This Document**
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [card.tsx](file://frontend/src/components/ui/card.tsx)
- [select.tsx](file://frontend/src/components/ui/select.tsx)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx)
- [label.tsx](file://frontend/src/components/ui/label.tsx)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [postcss.config.js](file://frontend/postcss.config.js)
- [package.json](file://frontend/package.json)
- [login-form.tsx](file://frontend/src/components/auth/login-form.tsx)
- [page.tsx](file://frontend/src/app/dashboard/page.tsx)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document describes the reusable UI component library built with shadcn/ui-inspired patterns in a Next.js application. It focuses on the Button, Input, Card, Select, Badge, Checkbox, Label, Tabs, and Textarea components. For each component, we explain props, variants, composition patterns, styling via Tailwind CSS and CSS custom properties, accessibility, and usage in forms and interactive contexts. We also provide guidance for customization, theme integration, responsive behavior, state/event handling, and extension strategies while maintaining design consistency.

## Project Structure
The UI components live under the frontend/src/components/ui directory and are composed with:
- Radix UI primitives for accessible interactions
- Class Variance Authority (CVA) for variant-driven styling
- Tailwind CSS with CSS custom properties for theming
- Utility helpers for class merging and formatting

```mermaid
graph TB
subgraph "Components"
BTN["Button<br/>button.tsx"]
INP["Input<br/>input.tsx"]
CARD["Card<br/>card.tsx"]
SEL["Select<br/>select.tsx"]
BADGE["Badge<br/>badge.tsx"]
CBX["Checkbox<br/>checkbox.tsx"]
LAB["Label<br/>label.tsx"]
TABS["Tabs<br/>tabs.tsx"]
TXT["Textarea<br/>textarea.tsx"]
end
subgraph "Styling"
TW["Tailwind Config<br/>tailwind.config.js"]
UTIL["Utils<br/>utils.ts"]
end
BTN --> TW
INP --> TW
CARD --> TW
SEL --> TW
BADGE --> TW
CBX --> TW
LAB --> TW
TABS --> TW
TXT --> TW
BTN --> UTIL
INP --> UTIL
CARD --> UTIL
SEL --> UTIL
BADGE --> UTIL
CBX --> UTIL
LAB --> UTIL
TABS --> UTIL
TXT --> UTIL
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L52)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L1-L23)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L52)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L1-L23)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

## Core Components
This section summarizes each component’s purpose, props, variants, and typical usage patterns.

- Button
  - Purpose: Action trigger with multiple variants and sizes.
  - Props: Inherits button attributes; supports variant and size via CVA; asChild for composition.
  - Variants: default, destructive, outline, secondary, ghost, link.
  - Sizes: default, sm, lg, icon.
  - Accessibility: Focus-visible ring, disabled state handled.
  - Composition: Use asChild to render links or other elements.

- Input
  - Purpose: Text field with consistent styling and focus states.
  - Props: Inherits input attributes; supports type and className.
  - Accessibility: Focus-visible ring, disabled state handled.

- Card
  - Purpose: Container with header, title, description, content, footer segments.
  - Composition: Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter.
  - Accessibility: Structural semantics via HTML elements.

- Select
  - Purpose: Accessible dropdown selection with scrollable viewport and item indicators.
  - Composition: Root, Group, Value, Trigger, Content, Label, Item, Separator, ScrollUp/Down buttons.
  - Accessibility: Uses Radix UI primitives with proper keyboard navigation and ARIA roles.

- Badge
  - Purpose: Small status or metadata label.
  - Props: Inherits HTML attributes; supports variant.
  - Variants: default, secondary, destructive, outline.

- Checkbox
  - Purpose: Binary selection with visual indicator.
  - Props: Inherits checkbox attributes; styled via Radix UI.
  - Accessibility: Focus-visible ring, disabled state, checked state.

- Label
  - Purpose: Associates text with form controls.
  - Props: Inherits label attributes; variant via CVA.
  - Accessibility: Peer relationship with form controls via Radix UI.

- Tabs
  - Purpose: Organize content into selectable sections.
  - Composition: Root, List, Trigger, Content.
  - Accessibility: Controlled activation state, keyboard navigation.

- Textarea
  - Purpose: Multi-line text input with consistent styling.
  - Props: Inherits textarea attributes; supports className.
  - Accessibility: Focus-visible ring, disabled state.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L24)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L25-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L5-L52)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L4-L23)

## Architecture Overview
The components follow a consistent pattern:
- Use Radix UI for accessible base behavior
- Apply CVA for variant-driven styles
- Merge classes with a utility that combines and deduplicates Tailwind classes
- Theme via CSS custom properties defined in Tailwind config

```mermaid
graph LR
CVA["CVA Variants<br/>button.tsx, badge.tsx, label.tsx"]
RADIX["Radix UI Primitives<br/>select.tsx, checkbox.tsx, tabs.tsx"]
UTILS["Class Merging<br/>utils.ts"]
THEME["Tailwind Theme<br/>tailwind.config.js"]
BTN["Button"] --> CVA
BTN --> UTILS
BTN --> THEME
SEL["Select"] --> RADIX
SEL --> UTILS
SEL --> THEME
CBX["Checkbox"] --> RADIX
CBX --> UTILS
CBX --> THEME
TABS["Tabs"] --> RADIX
TABS --> UTILS
TABS --> THEME
LAB["Label"] --> CVA
LAB --> UTILS
LAB --> THEME
BADGE["Badge"] --> CVA
BADGE --> UTILS
BADGE --> THEME
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L6-L8)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L6)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L4)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L5)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)

## Detailed Component Analysis

### Button
- Props
  - Inherits standard button attributes
  - variant: variant selection
  - size: size selection
  - asChild: renders child element instead of button
- Variants and Sizes
  - Variants: default, destructive, outline, secondary, ghost, link
  - Sizes: default, sm, lg, icon
- Composition
  - Supports rendering as a slot to wrap links or other elements
- Accessibility
  - Focus-visible ring and disabled state handled
- Usage Patterns
  - Submit buttons in forms
  - Navigation actions
  - Icon-only actions

```mermaid
classDiagram
class Button {
+variant : "default|destructive|outline|secondary|ghost|link"
+size : "default|sm|lg|icon"
+asChild : boolean
+onClick(event)
}
class buttonVariants {
+apply(variant,size,className) string
}
Button --> buttonVariants : "uses"
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L55)

### Input
- Props
  - Inherits standard input attributes
  - Supports type and className
- Accessibility
  - Focus-visible ring and disabled state handled
- Usage Patterns
  - Text/password/email inputs
  - Controlled via form libraries

```mermaid
classDiagram
class Input {
+type : string
+onChange(event)
}
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L24)

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L24)

### Card
- Composition
  - Card: container
  - CardHeader: top area
  - CardTitle: heading
  - CardDescription: subtitle
  - CardContent: body
  - CardFooter: bottom area
- Accessibility
  - Uses semantic HTML elements

```mermaid
classDiagram
class Card {
+className
}
class CardHeader {
+className
}
class CardTitle {
+className
}
class CardDescription {
+className
}
class CardContent {
+className
}
class CardFooter {
+className
}
Card <|-- CardHeader
Card <|-- CardContent
Card <|-- CardFooter
CardHeader <|-- CardTitle
CardHeader <|-- CardDescription
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

### Select
- Composition
  - Root, Group, Value, Trigger, Content, Label, Item, Separator, ScrollUpButton, ScrollDownButton
- Accessibility
  - Keyboard navigation, ARIA roles, portal rendering for overlay
- Usage Patterns
  - Dropdown selection lists
  - Options with separators and grouped labels

```mermaid
sequenceDiagram
participant U as "User"
participant T as "SelectTrigger"
participant C as "SelectContent"
participant V as "Viewport"
participant I as "SelectItem"
U->>T : Click
T->>C : Open dropdown
C->>V : Render options
U->>I : Select option
I-->>T : Update value
C-->>U : Close
```

**Diagram sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)

**Section sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)

### Badge
- Props
  - Inherits HTML attributes
  - variant: default, secondary, destructive, outline
- Usage Patterns
  - Status badges, labels, metadata chips

```mermaid
classDiagram
class Badge {
+variant : "default|secondary|destructive|outline"
}
class badgeVariants {
+apply(variant,className) string
}
Badge --> badgeVariants : "uses"
```

**Diagram sources**
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)

**Section sources**
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L25-L35)

### Checkbox
- Props
  - Inherits checkbox attributes
- Accessibility
  - Focus-visible ring, disabled state, checked state indicator

```mermaid
classDiagram
class Checkbox {
+checked : boolean
+onCheckedChange(checked)
}
```

**Diagram sources**
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)

**Section sources**
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)

### Label
- Props
  - Inherits label attributes
  - variant via CVA
- Accessibility
  - Peer relationship with form controls via Radix UI

```mermaid
classDiagram
class Label {
+className
}
class labelVariants {
+apply(className) string
}
Label --> labelVariants : "uses"
```

**Diagram sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L6-L8)

**Section sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L23)

### Tabs
- Composition
  - Tabs, TabsList, TabsTrigger, TabsContent
- Accessibility
  - Controlled activation, keyboard navigation

```mermaid
sequenceDiagram
participant U as "User"
participant TL as "TabsList"
participant TT as "TabsTrigger"
participant TC as "TabsContent"
U->>TT : Click tab
TT-->>TL : Activate tab
TL-->>TC : Show content
```

**Diagram sources**
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L5-L52)

**Section sources**
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L5-L52)

### Textarea
- Props
  - Inherits textarea attributes
- Accessibility
  - Focus-visible ring and disabled state

```mermaid
classDiagram
class Textarea {
+value : string
+onChange(event)
}
```

**Diagram sources**
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L4-L23)

**Section sources**
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L4-L23)

## Dependency Analysis
The components rely on:
- Radix UI for accessible primitives
- Class Variance Authority for variants
- Tailwind CSS with CSS custom properties for theme tokens
- Utility functions for class merging

```mermaid
graph TB
PKG["package.json"]
BTN["button.tsx"]
SEL["select.tsx"]
CBX["checkbox.tsx"]
TABS["tabs.tsx"]
LAB["label.tsx"]
BADGE["badge.tsx"]
UTIL["utils.ts"]
TW["tailwind.config.js"]
PKG --> BTN
PKG --> SEL
PKG --> CBX
PKG --> TABS
PKG --> LAB
PKG --> BADGE
BTN --> UTIL
SEL --> UTIL
CBX --> UTIL
TABS --> UTIL
LAB --> UTIL
BADGE --> UTIL
BTN --> TW
SEL --> TW
CBX --> TW
TABS --> TW
LAB --> TW
BADGE --> TW
```

**Diagram sources**
- [package.json](file://frontend/package.json#L23-L38)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L5)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L4)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L4)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L3)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L4)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L3)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)

**Section sources**
- [package.json](file://frontend/package.json#L23-L38)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)

## Performance Considerations
- Prefer variant composition over runtime conditionals to keep render paths predictable.
- Use asChild sparingly to avoid unnecessary DOM nodes.
- Keep className merges minimal; leverage CVA defaults to reduce prop passing.
- For large lists (e.g., Select viewport), ensure virtualization or pagination where appropriate.
- Avoid excessive re-renders by lifting state and callbacks to parent components when possible.

## Troubleshooting Guide
- Disabled state not applying
  - Verify disabled prop is passed and not overridden by className.
- Focus ring not visible
  - Ensure focus-visible utilities are enabled in Tailwind and not overridden.
- Variants not taking effect
  - Confirm variant and size props are passed correctly and className order allows overrides.
- Select overlay positioning
  - Check portal rendering and viewport sizing; ensure trigger dimensions are set via CSS variables.
- Checkbox checked state mismatch
  - Use controlled state with onCheckedChange and ensure data-state is applied.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L10-L18)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L70-L96)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L10-L24)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L14-L20)

## Conclusion
The UI library leverages Radix UI for accessibility, CVA for variant-driven styling, and Tailwind CSS with CSS custom properties for theming. Components are composable, accessible, and consistent. By following the patterns documented here—variants, composition, accessibility, and integration with form libraries—you can extend the library reliably while maintaining design consistency across the application.

## Appendices

### Styling and Theming
- Tailwind theme extends color palettes and border radius tokens mapped to CSS variables.
- Dark mode support via class strategy.
- Plugins include animations and forms for consistent base styles.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L76)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)

### Utilities
- Class merging utility ensures deterministic class ordering and deduplication.
- Formatting helpers for currency, distance, duration, and color mapping for difficulty/fairness.

**Section sources**
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L50)

### Practical Examples

- Form Validation with Button, Input, Label
  - Example demonstrates controlled inputs, form submission, loading states, and error display.
  - Components used: Button, Input, Label.

  **Section sources**
  - [login-form.tsx](file://frontend/src/components/auth/login-form.tsx#L20-L95)

- Dashboard Usage of Card, Badge, Tabs
  - Example shows metrics cards, status badges, and tabbed content sections.
  - Components used: Card, Badge, Tabs.

  **Section sources**
  - [page.tsx](file://frontend/src/app/dashboard/page.tsx#L103-L348)

### Component Customization and Extension
- Adding a new variant
  - Extend the variant definition in the component’s CVA and update defaultVariants if needed.
  - Keep className precedence consistent so consumers can override via className.
- Creating a custom component
  - Wrap a Radix primitive, apply CVA for variants, merge classes via the utility, and export a forwardRef component.
- Maintaining consistency
  - Centralize shared tokens in Tailwind config and use CSS variables for theme tokens.
  - Reuse existing variants and sizes rather than introducing new ones.

[No sources needed since this section provides general guidance]