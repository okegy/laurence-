# Styling and Theming

<cite>
**Referenced Files in This Document**
- [tailwind.config.js](file://frontend/tailwind.config.js)
- [globals.css](file://frontend/src/app/globals.css)
- [postcss.config.js](file://frontend/postcss.config.js)
- [package.json](file://frontend/package.json)
- [next.config.js](file://frontend/next.config.js)
- [button.tsx](file://frontend/src/components/ui/button.tsx)
- [card.tsx](file://frontend/src/components/ui/card.tsx)
- [input.tsx](file://frontend/src/components/ui/input.tsx)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx)
- [select.tsx](file://frontend/src/components/ui/select.tsx)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts)
- [utils.ts](file://frontend/src/lib/utils.ts)
- [layout.tsx](file://frontend/src/app/layout.tsx)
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
This document explains the styling and theming system built with TailwindCSS in the frontend. It covers the global CSS architecture, design tokens, dark mode support, utility-first patterns, component styling, animations, and the toast notification system. It also provides guidance for maintaining visual consistency, adding custom utilities, and extending the design system with new components and variations.

## Project Structure
The styling pipeline is configured via TailwindCSS and PostCSS, with design tokens defined in global CSS variables and consumed by Tailwind’s theme. Utility-first components are implemented using class composition and variant systems, while Radix UI primitives power interactive elements. A lightweight toast system integrates with the theme and animations.

```mermaid
graph TB
subgraph "Build Pipeline"
PC["postcss.config.js"]
TW["tailwind.config.js"]
PKG["package.json"]
end
subgraph "Global Styles"
GCSS["globals.css"]
LAYOUT["layout.tsx"]
end
subgraph "Components"
BTN["button.tsx"]
CARD["card.tsx"]
INPUT["input.tsx"]
BADGE["badge.tsx"]
SELECT["select.tsx"]
TOASTER["toaster.tsx"]
end
subgraph "Hooks & Utils"
UTOAST["use-toast.ts"]
UTILS["utils.ts"]
end
PC --> TW
PKG --> PC
LAYOUT --> GCSS
GCSS --> BTN
GCSS --> CARD
GCSS --> INPUT
GCSS --> BADGE
GCSS --> SELECT
GCSS --> TOASTER
TOASTER --> UTOAST
BTN --> UTILS
CARD --> UTILS
INPUT --> UTILS
BADGE --> UTILS
SELECT --> UTILS
```

**Diagram sources**
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L50)

**Section sources**
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)
- [tailwind.config.js](file://frontend/tailwind.config.js#L1-L76)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [layout.tsx](file://frontend/src/app/layout.tsx#L1-L30)

## Core Components
- Design tokens: CSS variables define semantic color roles and radius tokens. Dark mode toggles via a class applied to the root element.
- Tailwind configuration: Extends color palette, border radius scale, and adds keyframes/animations for smooth transitions. Plugins enable form styling and animated transitions.
- Global CSS: Applies base layer styles, sets up dark mode variables, and defines reusable utility classes for indicators.
- Component library: Buttons, cards, inputs, badges, selects, and toasts use semantic tokens and variant systems for consistent styling.

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L10-L76)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)

## Architecture Overview
The styling architecture follows a layered approach:
- Tokens: CSS variables in the base layer define semantic roles.
- Theme: Tailwind consumes tokens and extends design scales.
- Utilities: Tailwind utilities and component variants compose styles.
- Animations: Tailwind animations and Radix UI transitions provide motion.
- Notifications: A toast provider renders themed notifications with animations.

```mermaid
graph TB
Tokens["CSS Variables<br/>:root and .dark"]
Theme["Tailwind Theme<br/>colors, radii, keyframes"]
Utilities["Tailwind Utilities<br/>classes"]
Variants["Component Variants<br/>cva()"]
Animations["Animations<br/>accordion-*"]
Radix["Radix UI Primitives<br/>Select, Dialog, Toast"]
Components["UI Components<br/>Button, Card, Input, Badge, Select"]
Tokens --> Theme
Theme --> Utilities
Variants --> Components
Utilities --> Components
Animations --> Theme
Radix --> Components
```

**Diagram sources**
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L10-L76)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)

## Detailed Component Analysis

### Tailwind Configuration and Design Tokens
- Dark mode: Controlled via a class strategy to toggle between light and dark variable sets.
- Color system: Semantic roles map to CSS variables; Tailwind reads these via HSL values for dynamic themes.
- Border radius: Centralized via a token with derived sizes for large and small radii.
- Animations: Accordion animations are defined as keyframes and exposed as named animations.
- Plugins: Form styling plugin and animation plugin are enabled.

```mermaid
flowchart TD
Start(["Load Theme"]) --> ReadVars["Read CSS Variables<br/>:root and .dark"]
ReadVars --> ExtendTheme["Extend Tailwind Theme<br/>colors, borderRadius, keyframes"]
ExtendTheme --> Plugins["Enable Plugins<br/>forms, animate"]
Plugins --> Output(["Generated CSS Classes"])
```

**Diagram sources**
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L10-L76)

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L3-L76)

### Global CSS and Base Layer
- Base layer applies border and text colors globally, ensuring consistent borders and typography.
- Dark mode variables override semantic roles for contrast and readability.
- Reusable indicator classes encapsulate badge-like styles for fairness and difficulty metrics.

```mermaid
flowchart TD
BaseLayer["Base Layer<br/>*: apply border-border<br/>body: bg/background text/foreground"] --> Indicators["Indicator Classes<br/>.fairness-*, .difficulty-*"]
DarkMode["Dark Variables<br/>.dark block"] --> BaseLayer
Indicators --> Components["Components<br/>consume tokens"]
```

**Diagram sources**
- [globals.css](file://frontend/src/app/globals.css#L52-L103)

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L52-L103)

### Button Component (Variant System)
- Uses a variant system to define multiple styles and sizes with consistent focus and disabled states.
- Composes Tailwind utilities with semantic tokens for background, text, and border colors.
- Supports “as-child” pattern via a slot component for flexible DOM rendering.

```mermaid
classDiagram
class Button {
+variant : "default|destructive|outline|secondary|ghost|link"
+size : "default|sm|lg|icon"
+asChild : boolean
+className : string
}
class Variants {
+default : "bg-primary text-primary-foreground"
+destructive : "bg-destructive text-destructive-foreground"
+outline : "border border-input bg-background"
+secondary : "bg-secondary text-secondary-foreground"
+ghost : "hover : bg-accent hover : text-accent-foreground"
+link : "text-primary underline"
+size_default : "h-10 px-4 py-2"
+size_sm : "h-9 rounded-md px-3"
+size_lg : "h-11 rounded-md px-8"
+size_icon : "h-10 w-10"
}
Button --> Variants : "cva()"
```

**Diagram sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L1-L55)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Card Component (Semantic Composition)
- Composes semantic tokens for background, border, and text color.
- Provides header, title, description, content, and footer slots for structured layouts.

```mermaid
classDiagram
class Card {
+HTMLDivElement props
+ref : HTMLDivElement
}
class CardHeader
class CardTitle
class CardDescription
class CardContent
class CardFooter
Card --> CardHeader
Card --> CardTitle
Card --> CardDescription
Card --> CardContent
Card --> CardFooter
```

**Diagram sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L4-L68)

**Section sources**
- [card.tsx](file://frontend/src/components/ui/card.tsx#L1-L70)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Input Component (Focus and States)
- Inherits focus-visible ring and placeholder styling from semantic tokens.
- Maintains consistent padding and typography with utility classes.

**Section sources**
- [input.tsx](file://frontend/src/components/ui/input.tsx#L1-L24)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Badge Component (Variant System)
- Lightweight variant system for colored badges with consistent padding and border behavior.

**Section sources**
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L1-L35)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Select Component (Radix UI Integration)
- Uses Radix UI primitives for robust accessibility and behavior.
- Integrates Lucide icons for chevrons and check indicators.
- Consumes semantic tokens for background, text, and focus states.

**Section sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L157)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

### Toast Notification System
- Provider renders toast items with title, description, optional action, and close controls.
- Hook manages state, limits visible toasts, and schedules removal after a delay.
- Uses Radix UI toast primitives and Tailwind utilities for styling.

```mermaid
sequenceDiagram
participant User as "User"
participant Hook as "use-toast.ts"
participant Provider as "toaster.tsx"
participant Toast as "Radix Toast"
User->>Hook : toast({ title, description, action })
Hook->>Hook : addToast(id, open=true)
Hook-->>Provider : subscribe to state updates
Provider->>Toast : render Toast{id,title,description,action}
Toast-->>User : display with animation
User->>Toast : close
Toast->>Hook : onOpenChange(false)
Hook->>Hook : dismiss(id), remove after delay
Hook-->>Provider : update state
Provider->>Toast : unmount
```

**Diagram sources**
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L136-L163)
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L13-L35)

**Section sources**
- [toaster.tsx](file://frontend/src/components/ui/toaster.tsx#L1-L35)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L1-L185)

### Responsive Design and Typography
- Next Font Inter is applied globally for consistent typography.
- Container component centers content and sets max widths for larger screens.
- No custom breakpoints are defined; Tailwind’s default breakpoint scale is used.

**Section sources**
- [layout.tsx](file://frontend/src/app/layout.tsx#L2-L3)
- [tailwind.config.js](file://frontend/tailwind.config.js#L10-L17)
- [next.config.js](file://frontend/next.config.js#L1-L19)

### Dark Mode Support
- Light/dark variable sets are defined under :root and .dark respectively.
- Tailwind theme reads colors from CSS variables, enabling seamless switching via a class on the root element.

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)

### Animation Configurations
- Accordion animations are defined as keyframes and bound to named animations for smooth expand/collapse transitions.
- Radix UI content components animate in/out with fade and zoom transitions.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L59-L72)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L70-L96)

### Icon System Integration
- Lucide React icons are used within components (e.g., Select chevrons and item indicator).
- Icons inherit text color and sizing via utility classes.

**Section sources**
- [select.tsx](file://frontend/src/components/ui/select.tsx#L3)
- [package.json](file://frontend/package.json#L27)

### CSS-in-JS Patterns and Utilities
- Utility composition: A centralized function merges and deduplicates Tailwind classes.
- Variant composition: Components define variant maps and defaults using a variant system.
- Token-driven styling: Components rely on semantic tokens rather than hardcoded values.

**Section sources**
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)

## Dependency Analysis
The styling stack depends on TailwindCSS, PostCSS, and Radix UI. Build-time dependencies are declared in package.json and PostCSS configuration.

```mermaid
graph LR
Pkg["package.json"] --> Tailwind["tailwindcss"]
Pkg --> PostCSS["postcss"]
Pkg --> Autoprefixer["autoprefixer"]
Pkg --> Radix["@radix-ui/*"]
Pkg --> Lucide["lucide-react"]
Pkg --> Merge["tailwind-merge"]
Pkg --> CVa["class-variance-authority"]
Pkg --> CVA["@types/* for UI libs"]
PostCSS --> Tailwind
Tailwind --> Globals["globals.css"]
Radix --> Select["select.tsx"]
Lucide --> Select
Merge --> Utils["utils.ts"]
CVa --> Button["button.tsx"]
CVa --> Badge["badge.tsx"]
```

**Diagram sources**
- [package.json](file://frontend/package.json#L12-L43)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)
- [globals.css](file://frontend/src/app/globals.css#L1-L103)
- [button.tsx](file://frontend/src/components/ui/button.tsx#L3)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L2)
- [select.tsx](file://frontend/src/components/ui/select.tsx#L1-L3)
- [utils.ts](file://frontend/src/lib/utils.ts#L1-L2)

**Section sources**
- [package.json](file://frontend/package.json#L12-L43)
- [postcss.config.js](file://frontend/postcss.config.js#L1-L6)

## Performance Considerations
- Keep the content globs minimal to reduce CSS generation overhead.
- Prefer semantic tokens and variants to avoid duplicating styles.
- Use the merge utility to prevent class conflicts and reduce specificity.
- Limit the number of active toasts to improve rendering performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Dark mode not applying: Verify the class strategy and that the dark variable set is present.
- Missing animations: Ensure the animation plugin is enabled and keyframes are defined.
- Conflicting classes: Use the merge utility to deduplicate classes.
- Toast not dismissing: Confirm the hook is subscribed and the remove delay is configured.

**Section sources**
- [tailwind.config.js](file://frontend/tailwind.config.js#L3-L76)
- [use-toast.ts](file://frontend/src/hooks/use-toast.ts#L52-L68)
- [utils.ts](file://frontend/src/lib/utils.ts#L4-L6)

## Conclusion
The styling and theming system leverages TailwindCSS with semantic tokens, a variant-driven component model, and Radix UI primitives. It supports dark mode, animations, and a concise toast system. By adhering to the variant patterns and token usage, teams can maintain visual consistency and extend the design system efficiently.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Guidelines for Maintaining Design Consistency
- Use semantic tokens for colors, borders, and backgrounds.
- Define variants for components via a single source of truth.
- Keep global utilities minimal and purpose-built.
- Apply animations sparingly and consistently.

[No sources needed since this section provides general guidance]

### Creating Custom Utilities
- Add new utility classes in the base layer with clear naming.
- Reference semantic tokens to preserve theme alignment.
- Avoid hardcoding values; prefer tokens and spacing scales.

**Section sources**
- [globals.css](file://frontend/src/app/globals.css#L64-L103)

### Extending the Design System
- Introduce new component variants using the variant system.
- Add new tokens to the base layer and extend Tailwind’s theme.
- Provide wrappers around Radix UI primitives for consistent styling.

**Section sources**
- [button.tsx](file://frontend/src/components/ui/button.tsx#L6-L33)
- [badge.tsx](file://frontend/src/components/ui/badge.tsx#L5-L23)
- [globals.css](file://frontend/src/app/globals.css#L5-L59)
- [tailwind.config.js](file://frontend/tailwind.config.js#L18-L53)