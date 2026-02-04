# UI Component Library

<cite>
**Referenced Files in This Document**
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [select.tsx](file://frontend/src/components/ui/select.tsx)
- [card.tsx](file://frontend/src/components/ui/card.tsx)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx)
- [label.tsx](file://frontend/src/components/ui/label.tsx)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [package.json](file://frontend/package.json)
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
This document describes a reusable UI component library built with React and TypeScript, emphasizing consistency, accessibility, and developer experience. It covers the component set: Button, Input, Select, Card, Badge, Checkbox, Label, Textarea, Tabs, and Toaster. For each component, we explain props, styling patterns, theme integration via TailwindCSS, accessibility features, composition patterns, state management integration, and form validation support. We also include usage guidance, customization options, and performance optimization techniques.

## Project Structure
The UI components live under the frontend/src/components/ui directory, while shared utilities and styling are centralized in frontend/src/lib and configured via TailwindCSS. The toast system is implemented with a lightweight custom hook and Radix UI primitives.

```mermaid
graph TB
subgraph "Components"
BTN["Button"]
INP["Input"]
SEL["Select (Root, Trigger, Content, Item, etc.)"]
CARD["Card (Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter)"]
BADGE["Badge"]
CBX["Checkbox"]
LAB["Label"]
TXT["Textarea"]
TABS["Tabs (Root, List, Trigger, Content)"]
TSTR["Toaster"]
end
subgraph "Utilities"
UTIL["utils.ts<br/>cn()"]
THEME["tailwind.config.js<br/>theme tokens"]
end
subgraph "State & Notifications"
UTOAST["use-toast.ts<br/>toast hook"]
end
BTN --> UTIL
INP --> UTIL
SEL --> UTIL
CARD --> UTIL
BADGE --> UTIL
CBX --> UTIL
LAB --> UTIL
TXT --> UTIL
TABS --> UTIL
TSTR --> UTOAST
BTN --> THEME
INP --> THEME
SEL --> THEME
CARD --> THEME
BADGE --> THEME
CBX --> THEME
LAB --> THEME
TXT --> THEME
TABS --> THEME
TSTR --> THEME
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L1-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L52)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L1-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L1-L23)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L1-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L1-L52)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)

## Core Components
Below is a consolidated overview of each component’s purpose, key props, styling patterns, and accessibility characteristics. See the Detailed Component Analysis for implementation specifics.

- Button
  - Purpose: Primary action affordance with variants and sizes.
  - Key props: variant, size, asChild, plus native button attributes.
  - Accessibility: Inherits focus-visible styles; supports slot composition.
  - Theme integration: Uses semantic color tokens and transitions.

- Input
  - Purpose: Single-line text entry with consistent focus states.
  - Key props: type, plus native input attributes.
  - Accessibility: Focus ring, disabled states, placeholder text.
  - Theme integration: Inherits from semantic tokens.

- Select
  - Purpose: Accessible dropdown with groupings, items, and scroll controls.
  - Key props: Root, Trigger, Content, Item, Label, Separator; inherits primitive props.
  - Accessibility: Keyboard navigation, ARIA roles via Radix UI.
  - Theme integration: Popover and ring focus styles.

- Card
  - Purpose: Content grouping with header, title, description, content, and footer.
  - Key props: Native div/html attributes for each subcomponent.
  - Accessibility: Structural semantics via heading element for title.
  - Theme integration: Card background and border tokens.

- Badge
  - Purpose: Small status or metadata indicator.
  - Key props: variant, plus native div attributes.
  - Accessibility: Lightweight; ensure sufficient color contrast.
  - Theme integration: Variant-based color scheme.

- Checkbox
  - Purpose: Binary selection with visual indicator.
  - Key props: Primitive props; integrates with form libraries.
  - Accessibility: Focus ring, disabled states, checked state.
  - Theme integration: Border and checked background tokens.

- Label
  - Purpose: Associates text with form controls.
  - Key props: Primitive props; optional variant.
  - Accessibility: Peer-based disabled state handling.
  - Theme integration: Typography and disabled opacity.

- Textarea
  - Purpose: Multi-line text entry with consistent focus states.
  - Key props: Native textarea attributes.
  - Accessibility: Focus ring, disabled states.
  - Theme integration: Background and ring focus styles.

- Tabs
  - Purpose: Organize content into selectable sections.
  - Key props: Root, List, Trigger, Content; active state handled by primitives.
  - Accessibility: Keyboard navigation, active triggers.
  - Theme integration: Muted background and active foreground.

- Toaster
  - Purpose: Notification display with imperative API.
  - Key props: Imperative toast options; renders ToastProvider and Toast components.
  - Accessibility: Close button, viewport management.
  - State integration: Built on a custom hook with reducer and queue.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L55)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L24)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L25-L35)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L23)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L4-L23)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L5-L52)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L6-L185)

## Architecture Overview
The component library follows a modular, composition-first design:
- Shared utilities: cn() merges Tailwind classes safely.
- Theme tokens: TailwindCSS defines semantic variables consumed by components.
- Primitive integrations: Radix UI primitives provide accessible base behaviors.
- Composition patterns: asChild enables rendering components as different HTML tags.
- State and notifications: use-toast provides an imperative notification API.

```mermaid
graph TB
CN["utils.ts: cn()"]
THEME["tailwind.config.js<br/>semantic tokens"]
RADIX["@radix-ui/* primitives"]
LIB["Component Library<br/>ui/*"]
STATE["use-toast.ts<br/>toast hook"]
CN --> LIB
THEME --> LIB
RADIX --> LIB
STATE --> LIB
```

**Diagram sources**
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)

## Detailed Component Analysis

### Button
- Props
  - variant: default, destructive, outline, secondary, ghost, link.
  - size: default, sm, lg, icon.
  - asChild: render as a different tag via Slot.
  - Additional button attributes: disabled, type, onClick, etc.
- Styling patterns
  - Uses class-variance-authority for variant/size combinations.
  - Focus-visible ring and disabled pointer-events/opacity.
- Accessibility
  - Inherits focus-visible outline; supports slot composition for semantic tags.
- Composition
  - asChild allows rendering as anchor or span when needed.
- Usage example
  - See [button.tsx](file://frontend/src/components/ui/button.tsx#L41-L53) for forwardRef and variant application.

```mermaid
classDiagram
class Button {
+variant : "default|destructive|outline|secondary|ghost|link"
+size : "default|sm|lg|icon"
+asChild : boolean
+forwardRef<HTMLButtonElement>
}
class Variants {
+buttonVariants()
}
Button --> Variants : "applies"
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L55)

### Input
- Props
  - type: text, email, password, etc.
  - Additional input attributes: value, onChange, placeholder, disabled, etc.
- Styling patterns
  - Consistent border, background, focus ring, disabled opacity.
- Accessibility
  - Focus-visible outline; placeholder text; disabled cursor.
- Usage example
  - See [input.tsx](file://frontend/src/components/ui/input.tsx#L7-L21) for forwardRef and className merging.

```mermaid
flowchart TD
Start(["Render Input"]) --> Merge["Merge className with defaults"]
Merge --> Apply["Apply merged classes"]
Apply --> Focus["Focus-visible ring on interaction"]
Focus --> Disabled{"Disabled?"}
Disabled --> |Yes| Opacity["Set disabled opacity"]
Disabled --> |No| Normal["Normal interaction"]
Opacity --> End(["Done"])
Normal --> End
```

**Diagram sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L10-L19)

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L24)

### Select
- Subcomponents
  - Root, Group, Value, Trigger, Content, Label, Item, Separator, ScrollUp/Down buttons.
- Props
  - Trigger: inherits primitive trigger props; includes icon slot.
  - Content: position and portal behavior; popper offset logic included.
  - Item: selection indicator and item text.
- Styling patterns
  - Focus ring, disabled states, scroll buttons, and viewport sizing.
- Accessibility
  - Keyboard navigation, ARIA roles, and focus management via Radix UI.
- Usage example
  - See [select.tsx](file://frontend/src/components/ui/select.tsx#L12-L157) for Trigger, Content, Item, and Scroll buttons.

```mermaid
sequenceDiagram
participant User as "User"
participant Trigger as "SelectTrigger"
participant Content as "SelectContent"
participant Item as "SelectItem"
User->>Trigger : Click
Trigger->>Content : Open dropdown
User->>Item : Select option
Item-->>Trigger : Update value
Content-->>User : Close
```

**Diagram sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)

**Section sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)

### Card
- Subcomponents
  - Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter.
- Props
  - All accept native HTML attributes; layout and spacing are standardized.
- Styling patterns
  - Rounded borders, card background, and consistent padding.
- Accessibility
  - Semantic heading for title; ensure readable contrast.
- Usage example
  - See [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70) for component definitions.

```mermaid
classDiagram
class Card {
+HTMLDivElement
}
class CardHeader {
+flex column
+space-y-1.5
+p-6
}
class CardTitle {
+h3
+text-2xl
+font-semibold
}
class CardDescription {
+text-sm
+text-muted-foreground
}
class CardContent {
+p-6
+pt-0
}
class CardFooter {
+flex items-center
+p-6
+pt-0
}
Card --> CardHeader
Card --> CardTitle
Card --> CardDescription
Card --> CardContent
Card --> CardFooter
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L70)

### Badge
- Props
  - variant: default, secondary, destructive, outline.
  - Additional div attributes.
- Styling patterns
  - Circular pill shape, border, and variant colors.
- Accessibility
  - Ensure sufficient contrast against background.
- Usage example
  - See [badge.tsx](file://frontend/src/components/ui/badge.tsx#L25-L35) for Badge and badgeVariants.

```mermaid
flowchart TD
Start(["Render Badge"]) --> Variant["Resolve variant classes"]
Variant --> Merge["Merge with custom className"]
Merge --> Apply["Apply to div"]
Apply --> End(["Done"])
```

**Diagram sources**
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L33)

**Section sources**
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L25-L35)

### Checkbox
- Props
  - Inherits primitive checkbox props; integrates with form libraries.
- Styling patterns
  - Focus ring, disabled opacity, checked background/text tokens.
- Accessibility
  - Focus-visible outline; checked state indication.
- Usage example
  - See [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27) for Root and Indicator.

```mermaid
sequenceDiagram
participant User as "User"
participant CBX as "Checkbox"
participant Ind as "Indicator"
User->>CBX : Toggle
CBX->>Ind : Render check icon when checked
Ind-->>User : Visual feedback
```

**Diagram sources**
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L10-L24)

**Section sources**
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)

### Label
- Props
  - Inherits primitive label props; optional variant.
- Styling patterns
  - Peer-disabled cursor and opacity handling.
- Accessibility
  - Associates with form controls via peer targeting.
- Usage example
  - See [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L21) for forwardRef and labelVariants.

```mermaid
flowchart TD
Start(["Render Label"]) --> Apply["Apply labelVariants()"]
Apply --> Disabled{"Control disabled?"}
Disabled --> |Yes| Cursor["Peer disabled cursor"]
Disabled --> |No| Normal["Normal label"]
Cursor --> End(["Done"])
Normal --> End
```

**Diagram sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L6-L20)

**Section sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L23)

### Textarea
- Props
  - Native textarea attributes: rows, cols, placeholder, disabled, etc.
- Styling patterns
  - Consistent border, background, focus ring, disabled opacity.
- Accessibility
  - Focus-visible outline; placeholder text.
- Usage example
  - See [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L7-L20) for forwardRef and className merging.

```mermaid
flowchart TD
Start(["Render Textarea"]) --> Merge["Merge className with defaults"]
Merge --> Apply["Apply merged classes"]
Apply --> Focus["Focus-visible ring on interaction"]
Focus --> Disabled{"Disabled?"}
Disabled --> |Yes| Opacity["Set disabled opacity"]
Disabled --> |No| Normal["Normal interaction"]
Opacity --> End(["Done"])
Normal --> End
```

**Diagram sources**
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L10-L17)

**Section sources**
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L4-L23)

### Tabs
- Subcomponents
  - Root, List, Trigger, Content.
- Props
  - Active state handled by primitives; triggers highlight when active.
- Styling patterns
  - Muted background list; active background and text on triggers.
- Accessibility
  - Keyboard navigation; active trigger semantics.
- Usage example
  - See [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L7-L52) for List, Trigger, and Content.

```mermaid
sequenceDiagram
participant User as "User"
participant List as "TabsList"
participant Trigger as "TabsTrigger"
participant Content as "TabsContent"
User->>Trigger : Click tab
Trigger->>Content : Show associated content
Content-->>User : Render active panel
```

**Diagram sources**
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L7-L50)

**Section sources**
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L5-L52)

### Toaster
- Props
  - Imperative: toast({ title, description, action, variant }).
  - Renders ToastProvider and Toast components internally.
- State management
  - useToast manages a reducer-backed state with timeouts and dismissal queues.
- Accessibility
  - Close button, viewport management, and controlled open/close lifecycle.
- Usage example
  - See [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35) for Toaster and [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L165-L183) for hook API.

```mermaid
sequenceDiagram
participant App as "App"
participant Hook as "useToast()"
participant Provider as "ToastProvider"
participant Toast as "Toast"
App->>Hook : toast({title, description})
Hook->>Provider : Add toast to state
Provider->>Toast : Render toast
App->>Hook : dismiss(id)
Hook->>Provider : Remove/dismiss toast
```

**Diagram sources**
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L136-L163)

**Section sources**
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L6-L185)

## Dependency Analysis
The component library relies on:
- TailwindCSS for theming and utility classes.
- class-variance-authority for variant composition.
- clsx and tailwind-merge for safe class merging.
- Radix UI primitives for accessible base behaviors.
- Lucide icons for visual indicators.

```mermaid
graph LR
PKG["package.json<br/>dependencies"] --> TW["TailwindCSS"]
PKG --> CVA["class-variance-authority"]
PKG --> CLSX["clsx + tailwind-merge"]
PKG --> RADIX["@radix-ui/*"]
PKG --> ICONS["lucide-react"]
CVA --> UI["ui/* components"]
CLSX --> UI
RADIX --> UI
ICONS --> UI
TW --> UI
```

**Diagram sources**
- [package.json](file://frontend/package.json#L12-L43)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L6)

**Section sources**
- [package.json](file://frontend/package.json#L12-L43)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L6)

## Performance Considerations
- Prefer variant composition with class-variance-authority to avoid runtime branching.
- Use cn() to merge classes efficiently and prevent duplicates.
- Limit DOM nodes in Select Content and Tabs Content to reduce reflows.
- Defer heavy computations in toast actions; keep payloads minimal.
- Memoize derived values in parent components to avoid unnecessary re-renders.
- Keep component props flat and typed to enable efficient prop validation and tree-shaking.

## Troubleshooting Guide
- Button focus ring not visible
  - Ensure focus-visible styles are enabled and not overridden by global CSS.
  - Verify variant classes apply ring offsets appropriately.
- Select dropdown misaligned
  - Confirm portal rendering and popper positioning classes are present.
  - Check viewport sizing and trigger height/width variables.
- Checkbox not reflecting checked state
  - Ensure controlled usage with a state library or form library.
  - Verify data-[state=checked] classes are applied.
- Label not disabling with input
  - Confirm peer targeting is used and the associated control is disabled.
- Textarea overflow issues
  - Use min-h and resize utilities; avoid fixed heights for dynamic content.
- Tabs keyboard navigation not working
  - Ensure Tabs primitives are used and active state is managed.
- Toast not dismissing automatically
  - Check timeout queue and reducer logic; confirm onOpenChange is wired.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L70-L96)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L10-L24)
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L21)
- [textarea.tsx](file://frontend/src/components/ui/textarea.tsx#L7-L20)
- [tabs.tsx](file://frontend/src/components/ui/tabs.tsx#L22-L50)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L52-L121)

## Conclusion
This UI component library emphasizes consistent styling, robust accessibility, and developer ergonomics. By leveraging TailwindCSS semantic tokens, class-variance-authority, and Radix UI primitives, components remain flexible, accessible, and easy to compose. The toast system demonstrates a clean, imperative pattern for notifications, while utilities like cn() ensure predictable class merging. Adopting these patterns leads to scalable, maintainable UI development.

## Appendices

### Design System Principles
- Tokens-first theming via TailwindCSS variables.
- Component variants for consistent visual hierarchy.
- Accessibility-first primitives from Radix UI.
- Utility-first composition with cn() and clsx/tailwind-merge.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Responsive Behavior Patterns
- Use width utilities (w-full) for full-width components.
- Leverage container and padding tokens for consistent gutters.
- Avoid fixed widths in favor of max-width and padding for adaptive layouts.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L10-L17)

### TypeScript Integration and Prop Validation
- Components extend native HTML attributes for strong typing.
- VariantProps ensures variant and size props align with defined scales.
- use-toast returns typed helpers for imperative notifications.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L35-L39)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L4-L5)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L134-L163)

### Form Validation Support
- Integrate with react-hook-form and Zod resolvers for schema-driven validation.
- Use Label with peer targeting to reflect disabled states and errors.
- Checkbox and Select integrate with form control libraries for controlled state.

**Section sources**
- [label.tsx](file://frontend/src/components/ui/label.tsx#L10-L21)
- [checkbox.tsx](file://frontend/src/components/ui/checkbox.tsx#L6-L27)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L6-L157)
- [package.json](file://frontend/package.json#L36-L38)